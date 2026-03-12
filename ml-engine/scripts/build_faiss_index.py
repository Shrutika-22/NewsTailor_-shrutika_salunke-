"""
Build FAISS index from precomputed embeddings.
Creates both IndexFlatIP and IndexIVFFlat for scalable ANN search.
Saves as data/faiss_index.bin.
"""
import os
import numpy as np
import faiss

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
EMBEDDINGS_PATH = os.path.join(DATA_DIR, "embeddings.npy")
INDEX_PATH = os.path.join(DATA_DIR, "faiss_index.bin")


def main():
    print(f"Loading embeddings from {EMBEDDINGS_PATH}...")
    embeddings = np.load(EMBEDDINGS_PATH).astype(np.float32)
    print(f"Embeddings shape: {embeddings.shape}")
    n_vectors, dim = embeddings.shape

    print("Normalizing embeddings for cosine similarity (inner product)...")
    faiss.normalize_L2(embeddings)

    print(f"Building IndexFlatIP (exact search) with dimension={dim}...")
    flat_index = faiss.IndexFlatIP(dim)
    flat_index.add(embeddings)
    print(f"IndexFlatIP built with {flat_index.ntotal} vectors.")

    flat_index_path = INDEX_PATH
    faiss.write_index(flat_index, flat_index_path)
    print(f"IndexFlatIP saved to {flat_index_path}")

    if n_vectors >= 1000:
        nlist = 100
        print(f"\nBuilding IndexIVFFlat with nlist={nlist}...")
        quantizer = faiss.IndexFlatIP(dim)
        ivf_index = faiss.IndexIVFFlat(quantizer, dim, nlist, faiss.METRIC_INNER_PRODUCT)

        print("Training IVF index...")
        ivf_index.train(embeddings)
        ivf_index.add(embeddings)
        ivf_index.nprobe = 10
        print(f"IndexIVFFlat built with {ivf_index.ntotal} vectors.")

        ivf_path = os.path.join(DATA_DIR, "faiss_index_ivf.bin")
        faiss.write_index(ivf_index, ivf_path)
        print(f"IndexIVFFlat saved to {ivf_path}")

    print("\nVerifying index with a test query...")
    query = embeddings[0:1].copy()
    scores, indices = flat_index.search(query, 5)
    print("Top-5 results for first article:")
    for i in range(5):
        print(f"  Rank {i + 1}: Index={indices[0][i]}, Score={scores[0][i]:.4f}")

    print(f"\nIndex built with {n_vectors} vectors, ready for ANN search")
    print(f"Index file size: {os.path.getsize(flat_index_path) / (1024 * 1024):.1f} MB")


if __name__ == "__main__":
    main()
