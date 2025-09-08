import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer

def generate_embeddings(input_csv="/home/christopher/Documents/BIBLE_ASSISTANCE/src/clean_bible.csv", output_csv="bible_embeddings.csv"):
    # Load CSV
    df = pd.read_csv(input_csv)
    print(f"Loaded {len(df)} chunks from {input_csv}")
    
    # Initialize model
    model = SentenceTransformer('all-MiniLM-L12-v2')
    
    # Generate embeddings
    embeddings = model.encode(df['chunk_text'].tolist(), show_progress_bar=True, batch_size=32)
    
    # Add embeddings to DataFrame
    df['embedding'] = [emb.tolist() for emb in embeddings]
    
    # Save to CSV
    df.to_csv(output_csv, index=False)
    print(f"Saved {len(df)} embeddings to {output_csv}")
    return df

if __name__ == "__main__":
    generate_embeddings()