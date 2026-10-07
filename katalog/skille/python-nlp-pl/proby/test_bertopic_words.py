import os
docs = [l.strip() for l in open("docs_blog.txt", encoding="utf-8") if l.strip()]
from sentence_transformers import SentenceTransformer
from bertopic import BERTopic
model = SentenceTransformer(os.environ["MMLW_MODEL"], device="cpu")
embeddings = model.encode(docs)
topic_model = BERTopic(embedding_model=model, min_topic_size=2, language="polish")
topics, probs = topic_model.fit_transform(docs, embeddings)
for t in set(topics):
    if t == -1: continue
    print("Temat", t, "->", topic_model.get_topic(t)[:5])
