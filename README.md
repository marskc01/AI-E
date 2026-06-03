# AI-E / Hype Editor

AI-E is the foundation for Hype Editor: an autonomous AI-powered post-production platform intended to organise raw assets, understand footage, construct story, generate edit sequences, and prepare export-ready projects.

The product is not designed as a simple video-cutting demo. It is designed as a professional assistant editor, editor, story producer, post supervisor, and media manager inside one platform.

## Current Foundation

This repository currently contains the first architectural slice of the platform:

- A documented autonomous post-production architecture.
- Core domain models for projects, media assets, sequences, transcripts, selects, and edit decisions.
- An initial Ingest Engine that scans a project folder and produces a deterministic media manifest.

## Long-Term Engine Architecture

- **Ingest Engine**: file discovery, metadata extraction, media validation, media indexing.
- **Media Intelligence Engine**: scene detection, object detection, face detection, shot classification, camera movement analysis, quality scoring.
- **Transcription Engine**: speech recognition, speaker identification, transcript generation, search indexing.
- **Story Engine**: narrative structure, hook identification, emotional analysis, story arc construction, segment generation.
- **Edit Engine**: selects generation, assembly generation, timeline construction, sequence management.
- **Style Engine**: learning editor behaviour, pacing, preferences, and project types.
- **Project Engine**: bin creation, folder structure, sequence structure, export structures.
- **Export Engine**: Premiere exports, Resolve exports, XML generation, EDL generation, deliverables.

## Standard Project Structure

```text
01_FOOTAGE
02_AUDIO
03_GRAPHICS
04_MUSIC
05_EXPORTS
```

## Standard Sequence Structure

```text
00_SYNC
01_SELECTS
02_ASSEMBLY
03_ROUGHCUT_V1
04_FINECUT_V1
05_FINAL_V0.1
```

## Development

```bash
python -m pytest
```
