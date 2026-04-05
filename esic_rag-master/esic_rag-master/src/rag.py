import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

embedder = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


def crear_indice(df):

    print("[RAG] Generando embeddings e índice FAISS...")
    embeddings = embedder.encode(df["texto_rag"].tolist(), show_progress_bar=False)

    d = embeddings.shape[1]
    index = faiss.IndexFlatL2(d)
    index.add(np.array(embeddings).astype("float32"))

    return index


def buscar_y_responder(consulta, df, index):

    vec_query = embedder.encode([consulta]).astype("float32")
    dist, indices = index.search(vec_query, 15)  

    candidatos = df.iloc[indices[0]].copy()

    max_dist = dist[0].max() if dist[0].max() > 0 else 1
    candidatos["norm_dist"] = 1 - (dist[0] / max_dist)

    candidatos["rank_final"] = (
        candidatos["norm_dist"] * 0.6
        + candidatos["proteina_score"] * 0.2
        + candidatos["precio_score"] * 0.2
    )

    mejores = candidatos.sort_values("rank_final", ascending=False).head(3)

    contexto = "".join(
        [
            f"- {r['nombre']} | Precio: {r['precio']}€ | Proteínas: {r['proteinas']}g | Salud: {int(r['health_score'])}/100\n"
            for _, r in mejores.iterrows()
        ]
    )

    return f"**Asistente Nutricional:** Para '{consulta}', he encontrado estas opciones:\n\n{contexto}"


def consultar(df):

    id = crear_indice(df)
    while True:
        consulta = input("Introduce tu consulta (o 'salir' para terminar): ")
        if consulta.lower() == "salir":
            print("¡Hasta luego!")
            break
        respuesta = buscar_y_responder(consulta, df, id)
        print(respuesta)
