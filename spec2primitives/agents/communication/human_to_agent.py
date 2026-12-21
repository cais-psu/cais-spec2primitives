"""Human-to-agent communication: an agent answers the operator, and remembers the conversation.

The operator's message arrives as a "chat" and the answer leaves as a
"chat_reply". LlmAgent builds on HumanToAgent, so every agent has this part.
"""

from anthropic import AnthropicError
from spade.behaviour import CyclicBehaviour

from spec2primitives.settings import MEMORY_LENGTH


class HumanToAgent:
    """The part of an agent that talks with the operator."""

    def remember(self, text, answer):
        """Keep one exchange as text, without the documents, and drop the oldest beyond MEMORY_LENGTH."""
        self.conversation.append({"role": "user", "content": text})
        self.conversation.append({"role": "assistant", "content": answer})
        del self.conversation[: -2 * MEMORY_LENGTH]

    def forget(self):
        """Empty the memory, for a new conversation."""
        self.conversation.clear()

    class ChatInbox(CyclicBehaviour):
        """Answers each "chat" message, one at a time."""

        async def run(self):
            message = await self.receive(timeout=1)
            if message is None:
                return
            self.agent.logger.info("[chat] from %s: %s", message.sender, message.body)
            reply = message.make_reply()
            reply.set_metadata("type", "chat_reply")
            if message.get_metadata("reply_to"):
                # The CCA passed this message on: the answer goes to the one who asked.
                reply.to = message.get_metadata("reply_to")
            try:
                reply.body = await self.agent.ask_llm(message.body, may_ask=True)
            except AnthropicError as error:
                # Tell the operator, so that a failed call is not a silence on the page.
                self.agent.logger.error("[llm] %s", error)
                reply.body = f"LLM error: {error}"
            await self.send(reply)
