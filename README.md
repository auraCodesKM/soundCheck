<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/mark-dark.svg">
  <img src="docs/brand/mark-light.svg" width="88" alt="Soundcheck mark: a waveform ending in a check">
</picture>

# Soundcheck

**Indian English and Hindi speech dataset curation pipeline.**

[![code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
![audio: CC BY 4.0](https://img.shields.io/badge/audio-CC%20BY%204.0-lightgrey)
[![CI](https://github.com/auraCodesKM/soundCheck/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![Hugging Face: dataset](https://img.shields.io/badge/Hugging%20Face-dataset-FFD21E?logo=huggingface&logoColor=white)](https://huggingface.co/datasets/auraCodes/indian-english-hindi-tts-60min)
[![Kaggle: dataset](https://img.shields.io/badge/Kaggle-dataset-20BEFF?logo=kaggle&logoColor=white)](https://www.kaggle.com/datasets/kavinthakurkm/indian-english-hindi-tts-dataset)

![Python: 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![PyTorch: Silero VAD](https://img.shields.io/badge/PyTorch-Silero%20VAD-EE4C2C?logo=pytorch&logoColor=white)
![Sarvam: STT · LLM](https://img.shields.io/badge/Sarvam-STT%20%C2%B7%20LLM-1F2937)
![librosa: audio QC](https://img.shields.io/badge/librosa-audio%20QC-4B8BBE)
![pandas: manifest](https://img.shields.io/badge/pandas-manifest-150458?logo=pandas&logoColor=white)
![pytest: unit tests](https://img.shields.io/badge/pytest-unit%20tests-0A9EDC?logo=pytest&logoColor=white)

A reproducible pipeline that turns licence-verified YouTube audio into a text-to-speech dataset. It gates audio on acoustic quality before any paid API call, transcribes what survives, and puts every clip through human review. Its first output is a 555-clip, 73.2-minute Indian English and Hindi corpus.

[Dataset on Hugging Face](https://huggingface.co/datasets/auraCodes/indian-english-hindi-tts-60min) · [Kaggle + EDA notebook](https://www.kaggle.com/datasets/kavinthakurkm/indian-english-hindi-tts-dataset) · [Report](reports/report.pdf) · [Dataset card](dataset_card.md) · [Design rationale](PLAN.md)

</div>

> Built for the Sarvam AI ML & Speech Data Pipeline assignment. Transcription and emotion tags use Sarvam's STT and LLM APIs. Code is MIT; audio is CC BY 4.0.

## The problem

A small TTS corpus lives or dies on consistency: one clean voice, sentence-level clips, accurate transcripts, and a licence that allows reuse. Web audio is mostly none of those. Scraping it and transcribing everything is fast, but it spends API credits on audio that will be thrown away, and it hides the curation decisions that make the data trustworthy.

Soundcheck treats the work as curation and quality assurance. A source is fetched only if YouTube marks it Creative Commons Attribution. Audio is cut at voice-activity boundaries and rejected on SNR, clipping, loudness and length before it reaches a paid API. Every threshold lives in one config file with its rationale, and every human decision is logged per clip.

## What the funnel did

From [`reports/funnel.csv`](reports/funnel.csv), for the published dataset:

| Stage | Clips | Surviving |
|---|---:|---:|
| Segmented into voice-activity utterances | 640 | 100% |
| Passed acoustic QC (before any paid call) | 558 | 87.2% |
| Transcribed, single speaker and language confirmed | 558 | 87.2% |
| Accepted after human review | 555 | 86.7% |

The 82 clips rejected at acoustic QC cost no API credits. Every API response is cached, so rebuilding the dataset or retuning a threshold costs nothing.

**A threshold that was wrong, and how it showed.** The first acoustic gate rejected any clip whose true peak came within 0.5 dB of full scale. On the first source it rejected 83 of 88 clips. Listening showed why: YouTube audio is loudness-maximised, so peaks near 0 dBFS are normal, and real clipping was already caught by a separate clipping-ratio check. The peak gate was removed (the value is still measured and recorded), the clipping-ratio limit was relaxed from 0.1% to 1% of samples, and the pass rate on that source rose to 72%, with the noisy tail still rejected. The change is a diff in [`config/pipeline.yaml`](config/pipeline.yaml) and is written up in the [report](reports/report.pdf). A first Hindi source was also replaced after listening review, in favour of single-narrator studio reading.

## Pipeline

![Soundcheck pipeline: sources, fetch, segment and acoustic QC (640 to 558 clips, no paid calls); transcribe, verify, human review (558 to 555); normalize, emotion, build, publish.](docs/pipeline.svg)

Dashed boxes call Sarvam's APIs. Every response is cached on disk, so a rerun spends no credits.

Each stage is an independent, resumable module under [`src/`](src). Thresholds live in [`config/pipeline.yaml`](config/pipeline.yaml), sources and their licences in [`config/sources.yaml`](config/sources.yaml), and human decisions in [`review/review_log.csv`](review/review_log.csv).

## The dataset

| Property | Value |
|---|---|
| Languages | Indian English (`en-IN`), Hindi (`hi-IN`) |
| Size | 555 clips, 73.2 min (37.7 min English, 35.5 min Hindi) |
| Audio | mono, 24 kHz, 16-bit PCM WAV, loudness-normalised to −23 LUFS, silence-trimmed |
| Clip length | sentence-level utterances, 4.5–18.5 s (median 6.6 s) |
| Signal-to-noise | ≥ 22 dB on every clip (median 43 dB) |
| English source | NPTEL *Psychrometry* lectures (`nptelhrd`), single instructor, CC-BY |
| Hindi source | Bhoopendra Pandey, single-narrator reading of Premchand's essay *"साहित्य का उद्देश्य"*, CC-BY |
| Per-clip fields | `audio`, `text`, `language`, `emotion`, `duration_s`, `speaker`, `source_url`, `license`, `snr_db`, `lufs` |
| Licence | CC-BY-4.0, with per-clip attribution in the manifest |

| Language split | Per speaker |
|:---:|:---:|
| ![Language distribution](reports/figures/language_dist.png) | ![Per speaker](reports/figures/per_speaker.png) |

| Clip duration | Signal-to-noise ratio |
|:---:|:---:|
| ![Duration histogram](reports/figures/duration_hist.png) | ![SNR histogram](reports/figures/snr_hist.png) |

![Emotion and style tags](reports/figures/emotion_dist.png)
*Emotion and style tags, assigned by an LLM from the transcript text. Lecture and narration content is mostly neutral and
formal.*

## Quality

| Measure | Result | Source |
|---|---|---|
| Acoustic floor | SNR ≥ 22 dB on every clip; median 43 dB | [`data/manifest.csv`](data/manifest.csv) |
| Transcript edits in review | 1 of 225 English clips, 0 of 330 Hindi clips | [`reports/wer.json`](reports/wer.json) |
| ASR vs reviewed transcript | WER 0.05% (en-IN), 0.0% (hi-IN) | [`reports/wer.json`](reports/wer.json) |
| Licence | 555 of 555 clips carry YouTube's Creative Commons Attribution flag, recorded per clip | [`data/manifest.csv`](data/manifest.csv) |

The WER compares Sarvam's transcript with the version reviewers accepted, which started from that same transcript. It measures how much review changed, not independent transcription accuracy. A blind, hand-transcribed test set is the first item on the roadmap.

## Run it

Python 3.11. Publishing needs a Hugging Face token; transcription needs a Sarvam API key.

```bash
make setup                       # virtualenv + dependencies + .env from template
# edit .env: SARVAM_API_KEY (https://dashboard.sarvam.ai), HF_TOKEN (for publishing)

make all                         # s01..s05: fetch → segment → QC → transcribe → verify
make review                      # s06: interactive listen / accept / reject / correct
make post                        # s07..s09 + analysis + validation
make push                        # publish the Hugging Face dataset
```

`python -m pytest tests/ -q` runs the 6 audio and QC unit tests without API keys; CI runs them on every push. `python validate_dataset.py` checks dataset invariants and needs the built clips under `data/clips/`, which are not committed.

<details>
<summary>Tech stack</summary>

| Layer | Used |
|---|---|
| Acquisition | `yt-dlp` with licence metadata checks |
| Audio | silero-VAD (PyTorch), librosa, soundfile, pyloudnorm, SciPy |
| Speech and language | Sarvam STT (speech-to-text) and Sarvam LLM (emotion tags), with retries and a response cache |
| Dataset | Hugging Face `datasets` and Hub, Kaggle |
| Analysis | pandas, jiwer (WER/CER), Matplotlib, WeasyPrint report |
| CI | GitHub Actions: compile check and unit tests on every push |

</details>

## Limitations

- **Two speakers.** One English lecturer and one Hindi narrator. Consistent, but no speaker variety.
- **Small.** 73.2 minutes, enough to fine-tune or evaluate, not to train a voice from scratch.
- **Lecture English is disfluent.** Transcripts keep fillers as spoken; 21 of 225 English clips contain "uh" or "um".
- **Emotion tags come from text, not audio.** An LLM labels the transcript; lecture and narration content is mostly neutral.
- **No independent WER.** See above.

**Roadmap:** a blind hand-transcribed WER set, an audio-based emotion classifier, more speakers and a third Indian language, and forced alignment for word-level boundaries.

## Repository layout

```
config/      sources.yaml (curated URLs + licence), pipeline.yaml (all thresholds)
src/         s01..s09 stages, audition.py, analyze.py, utils/ (audio, sarvam_client, io)
review/      review_log.csv: per-clip human decisions (the curation record)
data/        manifest.csv (checksums + provenance + QC); raw/segments/clips are gitignored
reports/     report.md / report.pdf, funnel.csv, wer.json, figures/
kaggle/      Kaggle metadata, description and EDA notebook
run_pipeline.py   orchestrator     validate_dataset.py   dataset invariant checks
tests/       unit tests for the audio/QC core
```

## Licence and ethics

Pipeline code is MIT ([`LICENSE`](LICENSE)). Audio is CC BY 4.0, sourced only from videos carrying YouTube's Creative Commons Attribution flag, verified per clip and recorded with attribution in the manifest. TED (CC BY-ND), All India Radio (paid licence) and standard-licence news and podcast content were excluded on purpose; see [`config/sources.yaml`](config/sources.yaml) and the report's licensing section.
