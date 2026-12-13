
from rag.chat_assistant import ConversationalCodeAssistant


def main():

    assistant = ConversationalCodeAssistant()

    question = "How can I prevent SQL injection?"

    print("\nQuestion:")
    print(question)

    response = assistant.chat(question)

    print("\nAssistant Response:")
    print(response["answer"])

    print("\nRetrieved Knowledge:")
    for source in response["sources"]:
        print("\n--------------------")
        print(source)


if __name__ == "__main__":
    main()
