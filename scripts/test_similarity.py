from sklearn.metrics.pairwise import cosine_similarity

from app.services.embedding_service import generate_embeddings

sentences = [
    "The cat is sitting on the sofa.",
    "A kitten is resting on the couch.",
    "Python is a programming language.",
]

embeddings = generate_embeddings(sentences)

similarity_matrix = cosine_similarity(embeddings)

for i in range(len(sentences)):
    for j in range(i + 1, len(sentences)):
        print(f"\nSentence 1: {sentences[i]}")
        print(f"Sentence 2: {sentences[j]}")
        print(f"Similarity: {similarity_matrix[i][j]:.4f}")