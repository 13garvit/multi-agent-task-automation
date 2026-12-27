"""Quick manual check that Ollama answers. Run: python test_ollama.py"""


def main():
    import ollama

    response = ollama.chat(
        model="qwen2.5:7b",
        messages=[
            {
                "role": "user",
                "content": "Explain the role of a Planning Agent in a multi-agent task automation system in 5 points."
            }
        ]
    )

    print("\nOLLAMA RESPONSE:\n")
    print(response["message"]["content"])


if __name__ == "__main__":
    main()
