# imports textual
from textual.app import App, ComposeResult
from textual.widgets import Input, Markdown, Static, Header, Footer
from textual.containers import VerticalScroll
# imports ollama
import ollama
import asyncio
import re
import json
from pathlib import Path

class ChatApp(App):
    CSS_PATH = "styles.tcss"

    def __init__(self):
        super().__init__()
        self.messages = []
    
        # preferences file
        self.config_path = Path("preferences.json")
        self.preferences = {
            "theme": "nord"
        }

        # load preferences if file exists
        if self.config_path.exists():
            try:
                with open(self.config_path, "r") as f:
                    self.preferences.update(json.load(f))
            except Exception:
                pass
        # apply theme from preferences
        try:
            self.theme = self.preferences.get("theme", "nord")
        except Exception:
            pass
    
    def compose(self) -> ComposeResult:
        yield Header()
        yield VerticalScroll(id="chat")
        yield Input(placeholder="Write a message....", id="input")
        yield Footer()

    def save_preferences(self):
        try:
            with open(self.config_path, "w") as f:
                json.dump(self.preferences, f, indent=2)
        except Exception:
            pass

    def set_preference(self, key, value) -> None:
        self.preferences[key] = value
        self.save_preferences()

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        user_message = event.value
        event.input.value = ""

        chat = self.query_one("#chat")

        self.messages.append({"role": "user", "content": user_message})
        chat.mount(Markdown(f"**You:**\n\n```text\n{user_message}\n```"))
        thinking = Static("⏳ Qwen is thinking...", id="thinking")
        chat.mount(thinking)

        response = await asyncio.to_thread(
            ollama.chat,
            model="qwen3.5:0.8b",
            messages=self.messages
        )

        text = response["message"]["content"]
        # remove thinking indicator
        try:
            self.query_one("#thinking").remove()
        except Exception:
            pass


        self.messages.append({"role": "assistant", "content": text})

        chat.mount(
            Markdown(
                f"**Qwen:**\n\n{text}\n"
            )
        )

if __name__ == "__main__":
    ChatApp().run()