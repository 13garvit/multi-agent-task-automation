"""A fake Ollama client so the test suite runs offline, with no model."""

import core.llm as llm


class FakeOllama:
    """Returns queued replies, one per chat() call, in order."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.prompts = []

    def chat(self, model, messages, format=None, options=None):
        self.last_options = options
        self.prompts.append(messages[0]["content"])
        if not self.replies:
            raise AssertionError("FakeOllama ran out of queued replies")
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return {"message": {"content": reply}}

    def list(self):
        return {"models": [{"model": llm.DEFAULT_MODEL}]}


def install(replies):
    """Point core.llm at a FakeOllama and return it (restore with uninstall)."""
    fake = FakeOllama(replies)
    fake._original = llm.ollama
    fake._original_host = llm.OLLAMA_HOST
    llm.ollama = fake
    llm.OLLAMA_HOST = None
    return fake


def uninstall(fake):
    llm.ollama = fake._original
    llm.OLLAMA_HOST = fake._original_host
