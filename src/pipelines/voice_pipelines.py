
import streamlit as st
import numpy as np
import librosa
import io

from resemblyzer import VoiceEncoder, preprocess_wav


# -----------------------------------------
# 1. Load Voice Encoder
# -----------------------------------------

@st.cache_resource
def load_voice_encoder():
    return VoiceEncoder()


# -----------------------------------------
# 2. Convert Audio into Voice Embedding
# -----------------------------------------

def get_voice_embedding(audio_bytes):
    try:
        if not audio_bytes:
            return None

        encoder = load_voice_encoder()

        audio, sr = librosa.load(
            io.BytesIO(audio_bytes),
            sr=16000,
            mono=True
        )

        if len(audio) == 0:
            return None

        wav = preprocess_wav(audio, source_sr=sr)

        if len(wav) == 0:
            return None

        embedding = encoder.embed_utterance(wav)

        return embedding.astype(np.float32).tolist()

    except Exception as e:
        st.error(f"Voice recognition error: {e}")
        return None


# -----------------------------------------
# 3. Calculate Cosine Similarity
# -----------------------------------------

def cosine_similarity(embedding1, embedding2):
    embedding1 = np.asarray(embedding1, dtype=np.float32)
    embedding2 = np.asarray(embedding2, dtype=np.float32)

    if embedding1.shape != embedding2.shape:
        return -1.0

    norm1 = np.linalg.norm(embedding1)
    norm2 = np.linalg.norm(embedding2)

    if norm1 == 0 or norm2 == 0:
        return -1.0

    similarity = np.dot(embedding1, embedding2) / (norm1 * norm2)

    return float(similarity)


# -----------------------------------------
# 4. Identify One Speaker
# -----------------------------------------

def identify_speaker(
    new_embedding,
    candidates_dict,
    threshold=0.65
):

    if new_embedding is None or not candidates_dict:
        return None, 0.0

    best_sid = None
    best_score = -1.0

    for sid, stored_embedding in candidates_dict.items():

        if stored_embedding is None:
            continue

        try:
            score = cosine_similarity(
                new_embedding,
                stored_embedding
            )

            if score > best_score:
                best_score = score
                best_sid = sid

        except (ValueError, TypeError):
            continue

    if best_sid is not None and best_score >= threshold:
        return best_sid, best_score

    return None, max(best_score, 0.0)


# -----------------------------------------
# 5. Process Classroom Audio
# -----------------------------------------

def process_bulk_audio(
    audio_bytes,
    candidates_dict,
    threshold=0.65
):

    try:

        if not audio_bytes or not candidates_dict:
            return {}

        encoder = load_voice_encoder()

        audio, sr = librosa.load(
            io.BytesIO(audio_bytes),
            sr=16000,
            mono=True
        )

        if len(audio) == 0:
            return {}

        # Detect speech regions
        segments = librosa.effects.split(
            audio,
            top_db=30
        )

        identified_results = {}

        for start, end in segments:

            segment_audio = audio[start:end]

            # Very short segments are skipped
            if len(segment_audio) < sr * 1.0:
                continue

            # Generate embedding
            wav = preprocess_wav(
                segment_audio,
                source_sr=sr
            )

            if len(wav) == 0:
                continue

            embedding = encoder.embed_utterance(wav)

            # Match against enrolled students
            sid, score = identify_speaker(
                embedding,
                candidates_dict,
                threshold
            )

            if sid is not None:

                if (
                    sid not in identified_results
                    or score > identified_results[sid]
                ):

                    identified_results[sid] = float(score)

        return identified_results

    except Exception as e:

        st.error(f"Bulk audio processing error: {e}")

        return {}
