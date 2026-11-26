import torch
from langchain_core.embeddings import Embeddings

# INSTRUCTOR embeds "instruction + text". Documents and questions get different
# instructions, so a short question lands near the passage that answers it.
DOC_INSTRUCTION = "Represent the document for retrieval: "
QUERY_INSTRUCTION = "Represent the question for retrieving supporting documents: "


class InstructorEmbeddings(Embeddings):
    def __init__(self, model_name: str, device: str = "cpu"):
        from sentence_transformers import SentenceTransformer

        # bfloat16 halves memory (about 2.5 GB); T5 overflows in float16
        self.model = SentenceTransformer(model_name, device=device,
                                         model_kwargs={"torch_dtype": torch.bfloat16})
        self.model.set_pooling_include_prompt(False)   # pool over the text only, as INSTRUCTOR was trained

    def _encode(self, texts, instruction):
        vectors = self.model.encode(list(texts), prompt=instruction, batch_size=8,
                                    normalize_embeddings=True, convert_to_numpy=True)
        return vectors.astype("float32").tolist()

    def embed_documents(self, texts):
        return self._encode(texts, DOC_INSTRUCTION)

    def embed_query(self, text):
        return self._encode([text], QUERY_INSTRUCTION)[0]
