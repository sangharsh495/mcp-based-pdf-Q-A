import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "llama-3.3-70b-versatile"


# set a sane upper bound for the chat context size; for very large
# documents the client will trim to this length and still return a
# warning.  The real limit is imposed by the Groq API, so we catch
# errors during the request and retry with a smaller slice if
# necessary.
MAX_CONTEXT_CHARS = int(os.getenv("MAX_CONTEXT_CHARS", "120000"))


def _safe_preview(text: str, max_chars: int | None = MAX_CONTEXT_CHARS) -> str:
    """Truncate a document to `max_chars` characters.

    If `max_chars` is ``None`` the text is returned verbatim (no
    truncation).  This helper is also used in retry logic when the
    API reports that the message was too long.  Callers should pass
    ``context`` without trimming unless they explicitly want to
    override the default maximum.
    """
    if max_chars is None or len(text) <= max_chars:
        return text
    # indicate that trimming happened so the user can adjust the limit
    return text[:max_chars] + "\n\n...[trimmed due to length]..."


def ask_question(context: str, question: str) -> str:
    """Send document context + question to Groq, return answer."""
    def _call(msgs):
        return client.chat.completions.create(model=MODEL, messages=msgs)

    msgs = [
        {"role": "system", "content": "You are a helpful assistant. Answer using ONLY the document context provided. Give a clear, detailed answer. Use bullet points if helpful."},
        {"role": "user", "content": f"DOCUMENT:\n{_safe_preview(context)}\n\nQUESTION:\n{question}"},
    ]

    try:
        response = _call(msgs)
    except Exception as exc:
        # if the API complains about length or tokens, try again with a smaller slice
        msg = getattr(exc, 'message', '') or str(exc)
        if ('Please reduce the length' in msg or
                'invalid_request_error' in msg or
                'rate_limit_exceeded' in msg or
                'Request too large' in msg):
            # reduce more aggressively on token errors
            shrink = MAX_CONTEXT_CHARS // 4 if 'rate_limit_exceeded' in msg else MAX_CONTEXT_CHARS // 2
            shorter = _safe_preview(context, max_chars=shrink)
            msgs[1]["content"] = f"DOCUMENT:\n{shorter}\n\nQUESTION:\n{question}"
            response = _call(msgs)
        else:
            raise

    return response.choices[0].message.content


def summarize_document(context: str, style: str = "5") -> str:
    """Generate a summary according to the requested style.

    ``style`` may be:
    * "5"  – five bullet points (default)
    * "10" – ten bullet points
    * "para" – a paragraph summary
    """
    def _run(msgs):
        return client.chat.completions.create(model=MODEL, messages=msgs)

    # build user prompt based on requested style
    if style == "10":
        prompt_text = (
            "Summarize the following document in simple language.\n"
            "Return:\n1) 10 bullet key points\n2) Important definitions (if any)\n3) One-line overall summary\n\n"
            f"DOCUMENT:\n{_safe_preview(context)}"
        )
    elif style == "para":
        prompt_text = (
            "Provide a concise paragraph summary of the following document.\n\n"
            f"DOCUMENT:\n{_safe_preview(context)}"
        )
    else:  # default to 5 points
        prompt_text = (
            "Summarize the following document in simple language.\n"
            "Return:\n1) 5 bullet key points\n2) Important definitions (if any)\n3) One-line overall summary\n\n"
            f"DOCUMENT:\n{_safe_preview(context)}"
        )

    msgs = [
        {"role": "system", "content": "You are a helpful assistant that summarizes documents."},
        {"role": "user", "content": prompt_text},
    ]

    try:
        response = _run(msgs)
    except Exception as exc:
        msg = getattr(exc, 'message', '') or str(exc)
        if ('Please reduce the length' in msg or 'invalid_request_error' in msg or
                'rate_limit_exceeded' in msg or 'Request too large' in msg):
            shrink = MAX_CONTEXT_CHARS // 4 if 'rate_limit_exceeded' in msg else MAX_CONTEXT_CHARS // 2
            shorter = _safe_preview(context, max_chars=shrink)
            # rebuild the prompt based on style
            if style == "10":
                prompt_text = (
                    "Summarize the following document in simple language.\n"
                    "Return:\n1) 10 bullet key points\n2) Important definitions (if any)\n3) One-line overall summary\n\n"
                    f"DOCUMENT:\n{shorter}"
                )
            elif style == "para":
                prompt_text = (
                    "Provide a concise paragraph summary of the following document.\n\n"
                    f"DOCUMENT:\n{shorter}"
                )
            else:
                prompt_text = (
                    "Summarize the following document in simple language.\n"
                    "Return:\n1) 5 bullet key points\n2) Important definitions (if any)\n3) One-line overall summary\n\n"
                    f"DOCUMENT:\n{shorter}"
                )
            msgs[1]["content"] = prompt_text
            response = _run(msgs)
        else:
            raise
    return response.choices[0].message.content


def generate_questions(context: str, level: str, count: int) -> str:
    """Generate questions at specified difficulty."""
    def _run(msgs):
        return client.chat.completions.create(model=MODEL, messages=msgs)

    msgs = [
        {"role": "system", "content": "You are a helpful assistant that generates practice questions from documents."},
        {"role": "user", "content": (
            f"Generate {count} questions from this document.\n"
            f"Use Bloom's taxonomy for difficulty level (Remembering, Understanding, Applying, Analyzing, Evaluating, Creating): {level}.\n"
            "Mix types: MCQ, short answer, long answer.\nReturn as a numbered list.\n\n"
            f"DOCUMENT:\n{_safe_preview(context)}"
        )},
    ]

    try:
        response = _run(msgs)
    except Exception as exc:
        msg = getattr(exc, 'message', '') or str(exc)
        if ('Please reduce the length' in msg or 'invalid_request_error' in msg or
                'rate_limit_exceeded' in msg or 'Request too large' in msg):
            shrink = MAX_CONTEXT_CHARS // 4 if 'rate_limit_exceeded' in msg else MAX_CONTEXT_CHARS // 2
            shorter = _safe_preview(context, max_chars=shrink)
            msgs[1]["content"] = (
                f"Generate {count} questions from this document.\n"
                f"Use Bloom's taxonomy for difficulty level (Remembering, Understanding, Applying, Analyzing, Evaluating, Creating): {level}.\n"
                "Mix types: MCQ, short answer, long answer.\nReturn as a numbered list.\n\n"
                f"DOCUMENT:\n{shorter}"
            )
            response = _run(msgs)
        else:
            raise
    return response.choices[0].message.content
