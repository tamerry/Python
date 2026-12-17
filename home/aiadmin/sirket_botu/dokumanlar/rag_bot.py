import os
from langchain_community.document_loaders import DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.llms import Ollama
from langchain.chains import RetrievalQA

print("1. Dokümanlar yükleniyor...")
loader = DirectoryLoader('./dokumanlar', glob="**/*.*")
belgeler = loader.load()

print(f"Toplam {len(belgeler)} belge bulundu. Parçalara ayrılıyor...")
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
parcalar = text_splitter.split_documents(belgeler)

print("2. Metinler vektörlere dönüştürülüyor (Bu işlem biraz sürebilir)...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

vectordb = Chroma.from_documents(
    documents=parcalar, 
    embedding=embeddings, 
    persist_directory="./vektor_db"
)

print("3. Ollama (Gemma) modele bağlanıyor...")
llm = Ollama(model="gemma2:2b")

qa_chain = RetrievalQA.from_chain_type(
    llm=llm, 
    chain_type="stuff", 
    retriever=vectordb.as_retriever(search_kwargs={"k": 3})
)

print("\n--- SİSTEM HAZIR ---")
while True:
    soru = input("\nŞirket botuna sorunuz (Çıkmak için 'q' veya 'quit'): ")
    if soru.lower() in ['q', 'quit']:
        break
        
    print("Cevap düşünülüyor...")
    cevap = qa_chain.invoke(soru)
    print("\nCEVAP:\n", cevap['result'])