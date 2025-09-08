import psycopg2
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
import os

def test_vector_search(query_text, top_k=5):
    try:
        # Load environment variables
        load_dotenv()
        conn_string = os.getenv("DATABASE_URL")
        if not conn_string:
            raise ValueError("DATABASE_URL not found in .env file")
        
        # Encode query
        model = SentenceTransformer('all-MiniLM-L12-v2')
        query_embedding = model.encode([query_text])[0].tolist()
        
        # Connect to NeonDB
        conn = psycopg2.connect(conn_string)
        cursor = conn.cursor()
        
        # Set ef_search for HNSW
        cursor.execute("SET hnsw.ef_search = 40")
        
        # Query nearest neighbors with explicit vector cast
        cursor.execute("""
            SELECT book, chapter, start_verse, chunk_text,
                   (embedding <=> %s::vector) AS distance
            FROM bible_embeddings
            ORDER BY embedding <=> %s::vector
            LIMIT %s
        """, (query_embedding, query_embedding, top_k))
        
        results = cursor.fetchall()
        for row in results:
            print(f"{row[0]} {row[1]}:{row[2]} - {row[3]} (Distance: {row[4]:.4f})")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Error querying: {e}")
        if 'conn' in locals():
            conn.close()
        raise

if __name__ == "__main__":
    test_vector_search("verses about creation", 5)