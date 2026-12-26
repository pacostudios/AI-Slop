"""Higgs TTS 3 narration on an NVIDIA card, without a server.

Adapted from github.com/Saganaki22/Higgs_v3-TTS-ComfyUI (commit 8259e657), MIT License, see higgs-engine-LICENSE.txt.
The model itself has its own licence (Boson Higgs TTS 3): creators must credit "Boson AI's Higgs Audio" in the post.
"""
import json
from pathlib import Path

import torch
import torch.nn.functional as F
from safetensors import safe_open
from torch import nn

BOC, EOC, HOLE, RATE = 1024, 1025, -100, 24000
CODEC = "tied.embedding.modality_embeddings.0.model."
NAMES = {
    "tied.embedding.text_embedding.": "backbone.model.embed_tokens.",
    "body.layers.": "backbone.model.layers.",
    "body.norm.": "backbone.model.norm.",
    "tied.head.text_head.": "backbone.lm_head.",
    "tied.embedding.modality_embeddings.0.embedding.": "codes.",
    "tied.head.modality_heads.0.": "head.",
}


def map_name(name):
    if name.startswith(CODEC):
        return None
    for a, b in NAMES.items():
        if name.startswith(a):
            return b + name[len(a):]
    return name


class CodeTable(nn.Module):
    """One table for the 8 sound codebooks: turns codes into vectors, and vectors back into scores."""
    def __init__(self, books, vocab, hidden):
        super().__init__()
        self.weight = nn.Parameter(torch.empty(books * vocab, hidden), requires_grad=False)
        self.books, self.vocab = books, vocab

    def embed(self, codes):
        return F.embedding(codes + torch.arange(self.books, device=codes.device) * self.vocab, self.weight).sum(-2)

    def scores(self, h):
        return F.linear(h, self.weight).reshape(self.books, self.vocab).float()


class HiggsModel(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        from transformers import Qwen3Config, Qwen3ForCausalLM
        t, a = Qwen3Config(**cfg["text_config"]), cfg["audio_encoder_config"]
        t._attn_implementation = "sdpa"
        self.text_cfg = t
        self.backbone = Qwen3ForCausalLM(t)
        self.codes = CodeTable(a["num_codebooks"], a["vocab_size"], a["out_dim"])


def load_model(folder, device, dtype):
    cfg = json.loads((folder / "config.json").read_text(encoding="utf-8"))
    import transformers.models.qwen3.modeling_qwen3  # noqa: F401  must load before "meta" mode, or torch 2.8 fails
    with torch.device("meta"):
        m = HiggsModel(cfg)
    want, got = {n for n, _ in m.named_parameters()}, set()
    with safe_open(str(folder / "model.safetensors"), framework="pt", device="cpu") as f:
        for key in f.keys():
            n = map_name(key)
            if n is None or n not in want:
                continue
            owner, _, leaf = n.rpartition(".")
            mod = m.get_submodule(owner)
            t = f.get_tensor(key)
            if t.shape != getattr(mod, leaf).shape:
                raise RuntimeError(f"Unexpected shape for {key}")
            setattr(mod, leaf, nn.Parameter(t.to(device=device, dtype=dtype), requires_grad=False))
            got.add(n)
    missing = [n for n in want - got if n != "backbone.lm_head.weight"]
    if missing:
        raise RuntimeError(f"The voice model file is incomplete: {len(missing)} parts missing, first {missing[0]}")
    m.backbone.lm_head = nn.Identity()  # only needed for writing text
    rot = m.backbone.model.rotary_emb
    m.backbone.model.rotary_emb = type(rot)(m.text_cfg).to(device)  # its numbers are computed, not stored
    return m.eval()


def load_codec(folder):
    from transformers import HiggsAudioV2TokenizerConfig, HiggsAudioV2TokenizerModel
    cfg = json.loads((Path(__file__).parent / "higgs_codec_config.json").read_text(encoding="utf-8"))
    for k in ("architectures", "torch_dtype", "dtype", "transformers_version"):
        cfg.pop(k, None)
    codec = HiggsAudioV2TokenizerModel(HiggsAudioV2TokenizerConfig(**cfg)).float().eval()
    with safe_open(str(folder / "model.safetensors"), framework="pt", device="cpu") as f:
        state = {k[len(CODEC):]: f.get_tensor(k).float() for k in f.keys() if k.startswith(CODEC)}
    missing, _ = codec.load_state_dict(state, strict=False)
    if len(missing) > len(state) // 2:
        raise RuntimeError(f"The voice model file is incomplete: {len(missing)} sound parts missing")
    return codec


def delay(codes):
    t, n = codes.shape
    out = torch.full((t + n - 1, n), EOC, dtype=torch.long)
    for c in range(n):
        out[:c, c] = BOC
        out[c:c + t, c] = codes[:, c]
    return out


def undelay(rows):
    n = rows.shape[1]
    t = rows.shape[0] - n + 1
    return torch.stack([rows[c:c + t, c] for c in range(n)], 1)


class Higgs:
    def __init__(self, folder, device="cuda", dtype=torch.bfloat16):
        from tokenizers import Tokenizer
        folder = Path(folder)
        self.device = device
        self.tok = Tokenizer.from_file(str(folder / "tokenizer.json"))
        self.sp = {k: self.tok.token_to_id(f"<|{k}|>") for k in ("tts", "ref_audio", "ref_text", "text", "audio")}
        if any(self.sp[k] is None for k in ("tts", "ref_audio", "text", "audio")):
            raise RuntimeError("The voice tokenizer file is not the right one.")
        self.m = load_model(folder, device, dtype)
        self.codec = load_codec(folder)  # stays in normal memory, which leaves room on a 12 GB card

    @torch.inference_mode()
    def reference(self, wav):
        """Sound codes of a sample at 24 kHz, to keep the same narrator."""
        x = torch.as_tensor(wav).float().view(1, 1, -1)
        return self.codec.encode(x).audio_codes.squeeze(0).T.long().cpu()

    @staticmethod
    def join(a, b):
        return torch.cat([a, b])

    @torch.inference_mode()
    def say(self, text, seed, max_frames, ref=None, ref_text=None, temperature=0.8, top_p=0.95, top_k=50):
        """Returns (24 kHz samples, True when the speech ended by itself)."""
        torch.manual_seed(int(seed))
        m, sp = self.m, self.sp
        enc = lambda s: self.tok.encode(s, add_special_tokens=False).ids
        ids, late = [sp["tts"]], None
        if ref is not None:
            late = delay(ref).to(self.device)
            if ref_text and sp["ref_text"] is not None:
                ids += [sp["ref_text"], *enc(ref_text)]
            ids += [sp["ref_audio"], *[HOLE] * len(late)]
        ids += [sp["text"], *enc(text), sp["audio"]]
        t = torch.tensor(ids, device=self.device)
        x = m.backbone.model.embed_tokens(t.clamp_min(0))
        if late is not None:
            x[t == HOLE] = m.codes.embed(late).to(x.dtype)
        out = m.backbone.model(inputs_embeds=x[None], use_cache=True)
        n, rows, left, ended = m.codes.books, [], None, False
        for i in range(max_frames):
            s = m.codes.scores(out.last_hidden_state[0, -1:]) / temperature
            s = s.masked_fill(s < s.topk(top_k, -1).values[:, -1:], float("-inf"))
            srt, idx = s.sort(descending=True, dim=-1)
            p = srt.softmax(-1)
            srt = srt.masked_fill(p.cumsum(-1) - p > top_p, float("-inf"))
            c = idx.gather(-1, srt.softmax(-1).multinomial(1)).squeeze(-1)
            if i < n:
                c[i + 1:] = BOC
            elif left is not None:
                left -= 1
            elif int(c[0]) == EOC:
                left = n - 2
            rows.append(c.cpu())
            if left is not None and left <= 0:
                ended = True
                break
            out = m.backbone.model(inputs_embeds=m.codes.embed(c[None])[None].to(x.dtype), past_key_values=out.past_key_values, use_cache=True)
        self.info = f"{len(rows)} steps, {'ended' if ended else 'did not end'}"
        codes = undelay(torch.stack(rows)) if len(rows) >= n else torch.zeros(0, n, dtype=torch.long)
        codes = codes[(codes < BOC).all(1)]  # start and end marks are not sound
        self.info += f", {len(codes)} sound codes"
        if len(codes) < 5:
            return torch.zeros(0).numpy(), ended
        wav = self.codec.decode(codes.T[None]).audio_values.flatten().float()
        self.info += f", peak {float(wav.abs().max()):.3f}"
        if not torch.isfinite(wav).all():
            return torch.zeros(0).numpy(), ended
        return wav.numpy(), ended
