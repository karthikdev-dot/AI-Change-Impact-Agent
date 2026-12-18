
import ollama

response = ollama.chat(
    model="qwen2.5:3b",
    messages=[
        {
            "role": "user",
            "content": "Explain regression testing in simple words with an example."
        }
    ]
)

print(response["message"]["content"])
