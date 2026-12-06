#!/usr/bin/env python3
"""Who spoke when, on this computer, for the Imagineering transcribe skill.

    diarize_local.py <audio> <model_dir> <n>    print JSON [{start, end, speaker}]

Run by transcribe_engines.py through `uv run --with sherpa-onnx --with numpy --with av`, so
the plugin's own Python needs none of them. n is the number of speakers, 0 to choose 2-5 by
how well the voices separate. Downloads its two models into model_dir once, checked by
SHA-256 (exit 6 on a mismatch). Voiceprints stay in memory; nothing about a voice is written.

The steps: sherpa-onnx's pyannote segmentation finds the turns (its own clustering is not
used: with a threshold it splits one voice into many); one voiceprint per turn of 1 s or
more; k-means groups them (choose_groups); shorter turns join the nearest group.
"""
import hashlib
import json
import os
import sys
import tarfile
import urllib.request
from pathlib import Path

RELEASES = "https://github.com/k2-fsa/sherpa-onnx/releases/download"
SEGMENTATION = {
    "url": f"{RELEASES}/speaker-segmentation-models/sherpa-onnx-pyannote-segmentation-3-0.tar.bz2",
    "sha256": "24615ee884c897d9d2ba09bb4d30da6bb1b15e685065962db5b02e76e4996488",
    "file": "sherpa-onnx-pyannote-segmentation-3-0.tar.bz2",
    "model": "sherpa-onnx-pyannote-segmentation-3-0/model.onnx",
    "model_sha256": "220ad67ca923bef2fa91f2390c786097bf305bceb5e261d4af67b38e938e1079",
}
EMBEDDING = {  # the release tag really is spelt "recongition"
    "url": f"{RELEASES}/speaker-recongition-models/3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx",
    "sha256": "1a331345f04805badbb495c775a6ddffcdd1a732567d5ec8b3d5749e3c7a5e4b",
    "file": "3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx",
}
RATE = 16000
MIN_EMBED = 1.0     # seconds: shorter turns give unreliable voiceprints
MIN_ASSIGN = 0.25   # seconds: shorter still takes the nearest turn's speaker
TIMEOUT = 60       # seconds a model download may go without receiving anything
MIN_SHARE = 0.05    # a group under 5% of the clustered speech folds into its neighbour


class BadModel(Exception):
    pass


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def urlopen(url):
    """A stalled connection fails after TIMEOUT seconds instead of hanging the run forever."""
    return urllib.request.urlopen(url, timeout=TIMEOUT)


def fetch(url, expected, dest, opener=urlopen):
    """Download url to dest once; keep it only when its SHA-256 matches."""
    dest = Path(dest)
    if dest.is_file() and sha256(dest) == expected:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    try:
        with opener(url) as r, open(part, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
        if sha256(part) != expected:
            raise BadModel(f"{dest.name}: SHA-256 does not match; not used")
        os.replace(part, dest)
    finally:
        part.unlink(missing_ok=True)
    return dest


def ensure_models(model_dir, opener=urlopen):
    model_dir = Path(model_dir)
    seg = model_dir / SEGMENTATION["model"]
    if not (seg.is_file() and sha256(seg) == SEGMENTATION["model_sha256"]):
        archive = fetch(SEGMENTATION["url"], SEGMENTATION["sha256"],
                        model_dir / SEGMENTATION["file"], opener)
        with tarfile.open(archive) as tar:
            tar.extractall(model_dir, filter="data")
        archive.unlink()
        if sha256(seg) != SEGMENTATION["model_sha256"]:
            raise BadModel(f"{seg.name}: SHA-256 does not match; not used")
    emb = fetch(EMBEDDING["url"], EMBEDDING["sha256"], model_dir / EMBEDDING["file"], opener)
    return seg, emb


def choose_groups(voiceprints, durations, n=0, seed=0):
    """Group labels 0..k-1 for unit-length voiceprints. n > 0 fixes k; n = 0 picks k in 2-5
    by mean cosine silhouette, then folds any group under MIN_SHARE of the duration into the
    nearest remaining centre."""
    import numpy as np  # noqa: PLC0415
    X = np.asarray(voiceprints, dtype=float)
    if len(X) == 0:
        return []
    X = X / np.linalg.norm(X, axis=1, keepdims=True)
    dur = np.asarray(durations, dtype=float)
    if len(X) < 2 or n == 1:
        return [0] * len(X)
    if n:
        labels = _kmeans(X, min(n, len(X)), seed)
    else:
        best, labels = -2.0, None
        for k in range(2, min(5, len(X) - 1) + 1):
            lab = _kmeans(X, k, seed)
            s = _silhouette(X, lab)
            if s > best + 1e-9:
                best, labels = s, lab
        if labels is None:
            labels = _kmeans(X, 2, seed)
        labels = _fold_small(X, labels, dur)
    # renumber 0..k-1 in order of first appearance
    order = {}
    return [order.setdefault(int(lab), len(order)) for lab in labels]


def _kmeans(X, k, seed, starts=20, iters=100):
    import numpy as np  # noqa: PLC0415
    rng = np.random.default_rng(seed)
    best_labels, best_inertia = None, np.inf
    for _ in range(starts):
        centres = [X[rng.integers(len(X))]]
        for _ in range(1, k):  # k-means++
            d = np.min(((X[:, None, :] - np.array(centres)[None]) ** 2).sum(-1), axis=1)
            p = d / d.sum() if d.sum() > 0 else None
            centres.append(X[rng.choice(len(X), p=p)])
        C = np.array(centres)
        for _ in range(iters):
            labels = np.argmin(((X[:, None, :] - C[None]) ** 2).sum(-1), axis=1)
            newC = np.array([X[labels == j].mean(0) if (labels == j).any() else C[j] for j in range(k)])
            if np.allclose(newC, C):
                break
            C = newC
        inertia = ((X - C[labels]) ** 2).sum()
        if inertia < best_inertia:
            best_labels, best_inertia = labels, inertia
    return best_labels


def _silhouette(X, labels):
    import numpy as np  # noqa: PLC0415
    D = 1 - X @ X.T
    ks = np.unique(labels)
    if len(ks) < 2:
        return -1.0
    s = np.zeros(len(X))
    for i in range(len(X)):
        own = labels == labels[i]
        if own.sum() <= 1:
            continue
        a = D[i, own].sum() / (own.sum() - 1)
        b = min(D[i, labels == k].mean() for k in ks if k != labels[i])
        s[i] = (b - a) / max(a, b) if max(a, b) > 0 else 0.0
    return float(s.mean())


def _fold_small(X, labels, dur):
    import numpy as np  # noqa: PLC0415
    labels = np.array(labels)
    while True:
        ks = list(np.unique(labels))
        if len(ks) <= 1:
            return labels
        share = {k: dur[labels == k].sum() / dur.sum() for k in ks}
        small = min(ks, key=lambda k: share[k])
        if share[small] >= MIN_SHARE:
            return labels
        centres = {k: X[labels == k].mean(0) for k in ks}
        rest = [k for k in ks if k != small]
        target = max(rest, key=lambda k: float(centres[small] @ centres[k]))
        labels[labels == small] = target


def decode(audio):
    import av  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    out = []
    with av.open(str(audio)) as f:
        rs = av.AudioResampler(format="flt", layout="mono", rate=RATE)
        for frame in f.decode(audio=0):
            for r in rs.resample(frame):
                out.append(r.to_ndarray().reshape(-1))
        for r in rs.resample(None):
            out.append(r.to_ndarray().reshape(-1))
    return np.concatenate(out).astype("float32") if out else np.zeros(0, dtype="float32")


def diarize(audio, model_dir, n):
    import numpy as np  # noqa: PLC0415
    import sherpa_onnx  # noqa: PLC0415
    seg_model, emb_model = ensure_models(model_dir)
    threads = os.cpu_count() or 4
    cfg = sherpa_onnx.OfflineSpeakerDiarizationConfig(
        segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
            pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(model=str(seg_model)),
            num_threads=threads),
        embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=str(emb_model), num_threads=threads),
        clustering=sherpa_onnx.FastClusteringConfig(num_clusters=-1, threshold=0.5),
        min_duration_on=0.3, min_duration_off=0.5)
    samples = decode(audio)
    turns = [(s.start, s.end) for s in
             sherpa_onnx.OfflineSpeakerDiarization(cfg).process(samples).sort_by_start_time()]
    extractor = sherpa_onnx.SpeakerEmbeddingExtractor(
        sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=str(emb_model), num_threads=threads))

    def voiceprint(a, b):
        st = extractor.create_stream()
        st.accept_waveform(RATE, samples[int(a * RATE):int(b * RATE)])
        st.input_finished()
        v = np.array(extractor.compute(st))
        return v / np.linalg.norm(v)

    long_ = [i for i, (a, b) in enumerate(turns) if b - a >= MIN_EMBED]
    prints = [voiceprint(*turns[i]) for i in long_]
    groups = choose_groups(prints, [turns[i][1] - turns[i][0] for i in long_], n)
    speaker = dict(zip(long_, groups))
    if prints:
        P = np.array(prints)
        centres = {g: P[[j for j, x in enumerate(groups) if x == g]].mean(0) for g in set(groups)}
        for i, (a, b) in enumerate(turns):
            if i not in speaker and b - a >= MIN_ASSIGN:
                v = voiceprint(a, b)
                speaker[i] = max(centres, key=lambda g: float(v @ centres[g]))
    known = sorted(speaker)
    for i, (a, b) in enumerate(turns):
        if i not in speaker and known:
            near = min(known, key=lambda j: min(abs(turns[j][0] - b), abs(turns[j][1] - a)))
            speaker[i] = speaker[near]
    return [{"start": a, "end": b, "speaker": int(speaker.get(i, 0))} for i, (a, b) in enumerate(turns)]


def main(argv):
    if len(argv) != 4:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        print(json.dumps(diarize(argv[1], argv[2], int(argv[3]))))
    except BadModel as e:
        print(f"diarize_local.py: {e}", file=sys.stderr)
        return 6
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
