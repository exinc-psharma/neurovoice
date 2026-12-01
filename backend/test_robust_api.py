"""
End-to-end test of the noise-robust backend API.
Tests the /predict endpoint through FastAPI TestClient
with real audio samples.

Run from: neurovoice-main/backend/
"""
import sys
from pathlib import Path
from fastapi.testclient import TestClient
from main import app

sample_dir = Path(r"c:\Users\Dell\Desktop\parkinsons\experiments\diagnostics\samples\real")

print("=" * 80, flush=True)
print("END-TO-END API TEST: NOISE-ROBUST PREPROCESSING", flush=True)
print("=" * 80, flush=True)

with TestClient(app) as client:
    # 1. Health check
    print("\n[TEST 1] GET /health ...", flush=True)
    r = client.get("/health")
    print(f"  Status: {r.status_code}, Response: {r.json()}", flush=True)
    assert r.status_code == 200

    # 2. Pure noise should be REJECTED with descriptive error
    noise_path = sample_dir / "noise_sample_1.wav"
    if noise_path.exists():
        print(f"\n[TEST 2] POST /predict with pure noise ({noise_path.name}) ...", flush=True)
        with open(noise_path, "rb") as f:
            r = client.post("/predict", files={"file": (noise_path.name, f, "audio/wav")})
        print(f"  Status: {r.status_code}", flush=True)
        print(f"  Response: {r.json()}", flush=True)
        # Should return 400 with harmonicity gate message
        assert r.status_code == 400, f"Expected 400 rejection, got {r.status_code}"
        print("  -> PASS: Pure noise correctly rejected by harmonicity gate.", flush=True)

    # 3. Voice samples should process and classify
    for voice_file in sorted(sample_dir.glob("voice_sample_*.wav")):
        print(f"\n[TEST 3] POST /predict with {voice_file.name} ...", flush=True)
        with open(voice_file, "rb") as f:
            r = client.post("/predict", files={"file": (voice_file.name, f, "audio/wav")})
        print(f"  Status: {r.status_code}", flush=True)
        if r.status_code == 200:
            res = r.json()
            pd_prob = res.get("probability_parkinsons", 0)
            label = res.get("prediction_label", "?")
            print(f"  P(PD): {pd_prob*100:.1f}% | Label: {label}", flush=True)
        else:
            print(f"  Response: {r.json()}", flush=True)

    # 4. Test with real UCI dataset samples
    hc_dir = Path(r"c:\Users\Dell\Desktop\parkinsons\23849127\HC_AH\HC_AH")
    pd_dir = Path(r"c:\Users\Dell\Desktop\parkinsons\23849127\PD_AH\PD_AH")

    hc_wavs = sorted(hc_dir.glob("*.wav"))[:2] if hc_dir.exists() else []
    pd_wavs = sorted(pd_dir.glob("*.wav"))[:2] if pd_dir.exists() else []

    for wav in hc_wavs:
        print(f"\n[TEST 4-HC] POST /predict with UCI HC: {wav.name} ...", flush=True)
        with open(wav, "rb") as f:
            r = client.post("/predict", files={"file": (wav.name, f, "audio/wav")})
        if r.status_code == 200:
            res = r.json()
            print(f"  P(PD): {res['probability_parkinsons']*100:.1f}% | Label: {res['prediction_label']}", flush=True)
        else:
            print(f"  Status: {r.status_code} | {r.json()}", flush=True)

    for wav in pd_wavs:
        print(f"\n[TEST 4-PD] POST /predict with UCI PD: {wav.name} ...", flush=True)
        with open(wav, "rb") as f:
            r = client.post("/predict", files={"file": (wav.name, f, "audio/wav")})
        if r.status_code == 200:
            res = r.json()
            print(f"  P(PD): {res['probability_parkinsons']*100:.1f}% | Label: {res['prediction_label']}", flush=True)
        else:
            print(f"  Status: {r.status_code} | {r.json()}", flush=True)

print("\n" + "=" * 80, flush=True)
print("ALL TESTS COMPLETE.", flush=True)
print("=" * 80, flush=True)
