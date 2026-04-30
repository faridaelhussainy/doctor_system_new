from __future__ import annotations

import os
import re
import tempfile
from typing import Dict, List


def _format_prescription(medications: List[str], notes: str, instructions: str) -> str:
    lines: List[str] = []
    lines.append("Medications:")
    if medications:
        lines.extend([f"- {m}" for m in medications])
    else:
        lines.append("- (none parsed)")
    lines.append("")
    lines.append("Notes:")
    lines.append(notes.strip() or "(none)")
    lines.append("")
    lines.append("Instructions:")
    lines.append(instructions.strip() or "(none)")
    return "\n".join(lines).strip()


def _parse_prescription_text(transcript: str) -> Dict[str, object]:
    txt = transcript.strip()
    raw_lines = [ln.strip(" -\t") for ln in re.split(r"[\n\r]+", txt) if ln.strip()]
    meds: List[str] = []
    notes: List[str] = []
    instructions: List[str] = []
    med_markers = ("tablet", "capsule", "mg", "ml", "dose", "once", "twice", "daily", "every")
    instr_markers = ("before", "after", "with food", "without food", "sleep", "days", "hours")

    for ln in raw_lines:
        lnl = ln.lower()
        if any(k in lnl for k in med_markers) and len(ln) >= 4:
            meds.append(ln)
        elif any(k in lnl for k in instr_markers):
            instructions.append(ln)
        else:
            notes.append(ln)

    # Fallback by sentence split if lines are a single paragraph
    if len(raw_lines) <= 1 and txt:
        for sent in re.split(r"(?<=[.!؟])\s+", txt):
            s = sent.strip(" -\t")
            if not s:
                continue
            sl = s.lower()
            if any(k in sl for k in med_markers):
                meds.append(s)
            elif any(k in sl for k in instr_markers):
                instructions.append(s)
            else:
                notes.append(s)

    # Deduplicate preserve order
    seen = set()
    meds_unique = []
    for m in meds:
        key = m.lower()
        if key not in seen:
            seen.add(key)
            meds_unique.append(m)

    notes_text = "\n".join(notes).strip()
    instr_text = "\n".join(instructions).strip()
    return {
        "transcript": txt,
        "medications": meds_unique[:40],
        "notes": notes_text,
        "instructions": instr_text,
        "formattedText": _format_prescription(meds_unique, notes_text, instr_text),
    }


class WhisperService:
    _model = None

    @classmethod
    def _get_model(cls):
        if cls._model is not None:
            return cls._model
        try:
            from faster_whisper import WhisperModel
        except Exception as e:
            raise RuntimeError(
                "faster-whisper is not installed. Run: pip install faster-whisper"
            ) from e
        model_name = os.getenv("WHISPER_MODEL_SIZE", "small")
        device = os.getenv("WHISPER_DEVICE", "cpu")
        compute_type = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
        cls._model = WhisperModel(model_name, device=device, compute_type=compute_type)
        return cls._model

    @classmethod
    def transcribe_prescription_audio(cls, audio_bytes: bytes, filename: str = "audio.m4a"):
        if not audio_bytes:
            raise RuntimeError("No audio payload provided")
        if len(audio_bytes) < 256:
            raise RuntimeError("Audio payload too small")

        suffix = os.path.splitext(filename)[1] or ".m4a"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name
        try:
            model = cls._get_model()
            segments, _info = model.transcribe(
                tmp_path,
                beam_size=5,
                vad_filter=True,
            )
            transcript = " ".join(seg.text.strip() for seg in segments if seg.text.strip()).strip()
            if not transcript:
                raise RuntimeError("No speech detected in audio")
            return _parse_prescription_text(transcript)
        finally:
            try:
                os.remove(tmp_path)
            except Exception:
                pass

    @classmethod
    def transcribe_audio_text(cls, audio_bytes: bytes, filename: str = "audio.m4a") -> str:
        if not audio_bytes:
            raise RuntimeError("No audio payload provided")
        if len(audio_bytes) < 256:
            raise RuntimeError("Audio payload too small")
        suffix = os.path.splitext(filename)[1] or ".m4a"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name
        try:
            model = cls._get_model()
            segments, _info = model.transcribe(tmp_path, beam_size=5, vad_filter=True)
            transcript = " ".join(seg.text.strip() for seg in segments if seg.text.strip()).strip()
            if not transcript:
                raise RuntimeError("No speech detected in audio")
            return transcript
        finally:
            try:
                os.remove(tmp_path)
            except Exception:
                pass


def extract_consultation_report(transcript: str) -> Dict[str, object]:
    txt = transcript.strip()
    low = txt.lower()
    sentences = [s.strip() for s in re.split(r"(?<=[.!؟])\s+|\n+", txt) if s.strip()]

    symptom_terms = [
        "pain", "fever", "cough", "headache", "nausea", "vomiting", "dizziness", "fatigue",
        "shortness of breath", "chest pain", "diarrhea", "sore throat",
        "ألم", "حمى", "سعال", "صداع", "غثيان", "قيء", "دوخة", "إرهاق", "ضيق نفس",
    ]
    duration_markers = [
        r"\bfor\s+\d+\s*(day|days|week|weeks|month|months|hour|hours)\b",
        r"\bsince\s+\w+",
        r"\b\d+\s*(day|days|week|weeks|month|months|hour|hours)\b",
        r"\bمنذ\s+\d+\s*(يوم|أيام|أسبوع|أسابيع|شهر|أشهر|ساعة)\b",
    ]
    history_markers = ["history of", "known", "diabetes", "hypertension", "asthma", "allergy", "تاريخ مرضي", "سكر", "ضغط"]
    med_markers = ["mg", "ml", "tablet", "capsule", "tab", "syrup", "once", "twice", "daily", "دواء", "قرص", "شراب"]
    complaint_markers = ["complaint", "complains of", "reports", "يشكو", "الشكوى"]
    impression_markers = ["impression", "likely", "probable", "assessment", "suggests", "انطباع", "تشخيص مبدئي"]

    def uniq(items: List[str]) -> List[str]:
        seen = set()
        out = []
        for it in items:
            k = it.lower()
            if k in seen:
                continue
            seen.add(k)
            out.append(it)
        return out

    symptoms = []
    meds = []
    notes = []
    history = []
    complaint = ""
    impression = ""
    duration = ""
    highlighted = []

    for s in sentences:
        sl = s.lower()
        if not complaint and (any(k in sl for k in complaint_markers) or len(s.split()) <= 8):
            complaint = s
        if any(m in sl for m in med_markers):
            meds.append(s)
        if any(h in sl for h in history_markers):
            history.append(s)
        if any(i in sl for i in impression_markers):
            impression = impression or s
        if any(t in sl for t in symptom_terms):
            symptoms.append(s)
        notes.append(s)

    for pat in duration_markers:
        m = re.search(pat, low)
        if m:
            duration = m.group(0)
            break

    for kw in symptom_terms + history_markers + med_markers:
        if kw in low:
            highlighted.append(kw)

    if not complaint:
        complaint = sentences[0] if sentences else ""
    if not impression:
        impression = "Clinical impression not explicitly stated in transcript."

    report = {
        "chief_complaint": complaint,
        "symptoms": uniq(symptoms)[:20],
        "duration": duration,
        "medical_history": uniq(history)[:20],
        "medications": uniq(meds)[:20],
        "doctor_notes": "\n".join(notes[:12]),
        "impression": impression,
    }
    return {
        "transcript": txt,
        "report": report,
        "highlighted_keywords": uniq(highlighted)[:40],
    }
