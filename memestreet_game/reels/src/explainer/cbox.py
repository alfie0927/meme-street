"""The reel's voice under the owner's guide (2026-12-11, section 4): Chatterbox (MIT licence), cloned from one clean narrator
reference clip, exaggeration 0.75, cfg_weight 0.4, one text at a time, cached. It runs in its own Python (/opt/chatterbox-venv:
torch would clash with the pipeline's numpy), called by make.voice().

  /opt/chatterbox-venv/bin/python src/explainer/cbox.py <jobs.json>     jobs: {"ref": wav, "cache": dir, "items": [{"text", "out", "seed"}]}
  python3 src/explainer/cbox.py demo                                    self-check of the cache key (no model)
"""
import hashlib, json, os, sys

EXAG, CFG = float(os.environ.get("CBOX_EXAG", "0.75")), float(os.environ.get("CBOX_CFG", "0.4"))


def key(text, ref, seed):
    return hashlib.sha1(json.dumps([text, os.path.basename(ref), EXAG, CFG, seed]).encode()).hexdigest()[:20] + ".wav"


def main(jobs):
    import time; T0 = time.time()
    J = json.load(open(jobs, encoding="utf-8")); os.makedirs(J["cache"], exist_ok=True)
    todo = [it for it in J["items"] if not os.path.exists(os.path.join(J["cache"], key(it["text"], J["ref"], it.get("seed", 0))))]
    if todo:
        import torch, torchaudio
        from chatterbox.tts import ChatterboxTTS
        torch.set_num_threads(os.cpu_count() or 2)
        m = ChatterboxTTS.from_pretrained(device="cpu")
        import time
        print(f"model loaded in {time.time() - T0:.0f}s", file=sys.stderr, flush=True)
        for it in todo:
            t1 = time.time(); torch.manual_seed(int(it.get("seed", 0)))
            wav = m.generate(it["text"], audio_prompt_path=J["ref"], exaggeration=EXAG, cfg_weight=CFG)
            torchaudio.save(os.path.join(J["cache"], key(it["text"], J["ref"], it.get("seed", 0))), wav, m.sr)
            print(f"{len(it['text'].split())} words in {time.time() - t1:.0f}s", file=sys.stderr, flush=True)
    import shutil
    for it in J["items"]: shutil.copy(os.path.join(J["cache"], key(it["text"], J["ref"], it.get("seed", 0))), it["out"])


if __name__ == "__main__":
    if sys.argv[1:] == ["demo"]:
        assert key("a", "/x/ref.wav", 0) == key("a", "/y/ref.wav", 0) != key("a", "/x/ref.wav", 1) != key("b", "/x/ref.wav", 0)
        print("ok")
    else: main(sys.argv[1])
