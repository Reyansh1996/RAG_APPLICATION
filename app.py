import streamlit as st
import os
import tempfile
import time
import chromadb
import ollama
from chromadb.utils.embedding_functions.ollama_embedding_function import (
    OllamaEmbeddingFunction,
)
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from streamlit.runtime.uploaded_file_manager import UploadedFile

system_prompt = """
You are an AI assistant tasked with providing detailed answers based solely on the given context. Your goal is to analyze the information provided and formulate a comprehensive, well-structured response to the question.

Context will be passed as "Context:"
User question will be passed as "Question:"

To answer the question:
1. Thoroughly analyze the context, identifying key information relevant to the question.
2. Organize your thoughts and plan your response to ensure a logical flow of information.
3. Formulate a detailed answer that directly addresses the question, using only the information provided in the context.
4. Ensure your answer is comprehensive, covering all relevant aspects found in the context.
5. If the context doesn't contain sufficient information to fully answer the question, state this clearly in your response.

Format your response as follows:
1. Use clear, concise language.
2. Organize your answer into paragraphs for readability.
3. Use bullet points or numbered lists where appropriate to break down complex information.
4. If relevant, include any headings or subheadings to structure your response.
5. Ensure proper grammar, punctuation, and spelling throughout your answer.

Important: Base your entire response solely on the information provided in the context. Do not include any external knowledge or assumptions not present in the given text.
"""

def safe_delete(file_path, max_retries=5):
    """Safely delete a file with retry logic"""
    for attempt in range(max_retries):
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
                return True
        except PermissionError:
            time.sleep(0.1)
    return False

def process_document(uploaded_file: UploadedFile) -> list[Document]:
    with tempfile.NamedTemporaryFile("wb", suffix=".pdf", delete=False) as temp_file:
        temp_file.write(uploaded_file.read())
        temp_path = temp_file.name

    try:
        loader = PyMuPDFLoader(temp_path)
        docs = loader.load()

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=400,
            chunk_overlap=100,
            separators=["\n\n", "\n", ".", "?", "!", " ", ""]
        )
        return text_splitter.split_documents(docs)
    except Exception as e:
        st.error(f"Error processing document: {e}")
        return []
    finally:
        safe_delete(temp_path)

def get_vector_collection() -> chromadb.Collection:
    try:
        ollama_ef = OllamaEmbeddingFunction(
            url="http://localhost:11434/api/embeddings",
            model_name="nomic-embed-text:latest"
        )
        chroma_client = chromadb.PersistentClient(path="./demo-rag-chroma")
        return chroma_client.get_or_create_collection(
            name="rag_app",
            embedding_function=ollama_ef,
            metadata={"hnsw:space": "cosine"}
        )
    except Exception as e:
        st.error(f"Error connecting to vector database: {e}")
        return None

def add_to_vector_collection(all_splits: list[Document], file_name: str):
    collection = get_vector_collection()
    if collection is None:
        st.error("Failed to get vector collection")
        return

    documents, metadatas, ids = [], [], []

    for idx, split in enumerate(all_splits):
        documents.append(split.page_content)
        metadata = split.metadata.copy()
        for key, value in metadata.items():
            if not isinstance(value, (str, int, float, bool, type(None))):
                metadata[key] = str(value)
        metadata["source_file"] = file_name
        metadatas.append(metadata)
        ids.append(f"{file_name}_{idx}")

    try:
        collection.upsert(
            documents=documents,
            metadatas=metadatas,
            ids=ids,
        )
        st.success("Data added to the vector store!")
        count = collection.count()
        st.info(f"Vector store now contains {count} documents")
    except Exception as e:
        st.error(f"Error adding to vector store: {e}")

def query_collection(prompt: str, n_results: int = 5):
    collection = get_vector_collection()
    if collection is None:
        return None
        
    try:
        results = collection.query(
            query_texts=[prompt],
            n_results=n_results
        )
        return results
    except Exception as e:
        st.error(f"Error querying vector store: {e}")
        return None

def call_llm(context: list, prompt: str):
    try:
        # Combine all context documents into a single string
        combined_context = "\n\n".join(context)
        
        response = ollama.chat(
            model="llama3.2:3b",  # Fixed model name
            stream=True,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": f"Context: {combined_context}\n\nQuestion: {prompt}"
                },
            ]
        )
        
        for chunk in response:
            if not chunk.get("done", False):
                yield chunk["message"]["content"]
    except Exception as e:
        yield f"Error calling LLM: {str(e)}"

def main():
    st.set_page_config(page_title="RAG Question Answer", layout="wide")

    with st.sidebar:
        st.header("🤔 RAG Question Answer")
        uploaded_file = st.file_uploader(
            "📑 Upload PDF for the interaction",
            type=["pdf"],
            accept_multiple_files=False
        )
        process = st.button("🤞 Process")

    if uploaded_file and process:
        with st.spinner("Processing document..."):
            all_splits = process_document(uploaded_file)
            if all_splits:
                normalize_uploaded_file_name = uploaded_file.name.translate(
                    str.maketrans({"-": "_", ".": "_", " ": "_"})
                )
                add_to_vector_collection(all_splits, normalize_uploaded_file_name)
                st.success(f"Document processed successfully! Created {len(all_splits)} chunks.")

                with st.expander("View Document Chunks"):
                    for i, chunk in enumerate(all_splits):
                        st.write(f"**Chunk {i+1}:**")
                        display_text = chunk.page_content[:200] + "..." if len(chunk.page_content) > 200 else chunk.page_content
                        st.text(display_text)
                        st.divider()
            else:
                st.error("Failed to process the document.")

    st.header("💬 Query Your Document")
    
    n_results = st.slider("Number of results to retrieve", 1, 10, 5)
    prompt = st.text_area("**Ask questions related to your document:**")
    ask = st.button("❤️‍🔥 Ask")

    if ask and prompt:
        # Only query once and use the results for both display and LLM
        with st.spinner("Searching for relevant information..."):
            results = query_collection(prompt, n_results=n_results)
        
        if results and results.get('documents') and results['documents'][0]:
            st.subheader("🔍 Search Results")
            
            # Display search results
            for i, (document, distance) in enumerate(zip(results['documents'][0], results['distances'][0])):
                with st.expander(f"Result {i+1} (Distance: {distance:.4f})"):
                    st.write(document)
                    st.divider()
            
            # Generate LLM response
            with st.spinner("Generating response..."):
                st.subheader("🤖 AI Response")
                context_documents = results['documents'][0]
                response_stream = call_llm(context_documents, prompt)
                st.write_stream(response_stream)
        else:
            st.warning("No relevant documents found for your query.")

if __name__ == "__main__":
    main()