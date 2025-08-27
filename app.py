import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory

# Load environment variables
load_dotenv()

def create_vectorstore(data_path="./data", vectorstore_path="./vectorstore"):
    """Create and save FAISS vectorstore from documents"""
    # Load documents
    if os.path.exists(data_path):
        loader = DirectoryLoader(data_path, glob="**/*.txt", loader_cls=TextLoader)
        documents = loader.load()
    else:
        # Fallback to sample data
        documents = [
            {"page_content": "This is a sample document for the RAG chatbot. It contains information about artificial intelligence, machine learning, and natural language processing.", "metadata": {"source": "sample.txt"}},
            {"page_content": "LangChain is a framework for developing applications powered by language models. It provides components for working with LLMs.", "metadata": {"source": "langchain.txt"}},
            {"page_content": "RAG (Retrieval-Augmented Generation) combines retrieval systems with generative models to provide more accurate and context-aware responses.", "metadata": {"source": "rag.txt"}}
        ]

    # Split documents
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len
    )

    if isinstance(documents[0], dict):
        # Handle dict format
        texts = [doc["page_content"] for doc in documents]
        metadatas = [doc["metadata"] for doc in documents]
    else:
        # Handle Document objects
        splits = text_splitter.split_documents(documents)
        texts = [doc.page_content for doc in splits]
        metadatas = [doc.metadata for doc in splits]

    # Create embeddings
    embeddings = OpenAIEmbeddings(
        model=os.getenv("EMBEDDING_MODEL", "text-embedding-ada-002")
    )

    # Create vectorstore
    vectorstore = FAISS.from_texts(texts, embeddings, metadatas)

    # Save vectorstore
    vectorstore.save_local(vectorstore_path)
    return vectorstore

def get_chatbot_chain(vectorstore_path="./vectorstore"):
    """Create conversational retrieval chain"""
    # Load vectorstore
    if os.path.exists(vectorstore_path):
        embeddings = OpenAIEmbeddings(
            model=os.getenv("EMBEDDING_MODEL", "text-embedding-ada-002")
        )
        vectorstore = FAISS.load_local(vectorstore_path, embeddings, allow_dangerous_deserialization=True)
    else:
        vectorstore = create_vectorstore()

    # Create LLM
    llm = ChatOpenAI(
        model_name=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
        temperature=float(os.getenv("TEMPERATURE", "0.1")),
        openai_api_key=os.getenv("OPENAI_API_KEY")
    )

    # Create memory
    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True
    )

    # Create chain
    qa_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
        memory=memory,
        verbose=False
    )

    return qa_chain

def chat_with_bot(question, chat_history=[]):
    """Chat with the RAG chatbot"""
    qa_chain = get_chatbot_chain()
    result = qa_chain({"question": question, "chat_history": chat_history})
    return result["answer"]

# Console demo (for testing)
if __name__ == "__main__":
    print("🤖 Intelligent Knowledge-Base Chatbot")
    print("=" * 50)

    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Please set your OPENAI_API_KEY in the .env file")
        exit(1)

    chat_history = []
    while True:
        query = input("\n👤 You: ")
        if query.lower() in ["exit", "quit", "bye"]:
            print("👋 Goodbye!")
            break

        try:
            answer = chat_with_bot(query, chat_history)
            chat_history.append((query, answer))
            print(f"\n🤖 Bot: {answer}")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
