AI HelpDesk
В этом задании вам предстоит реализовать RAG-пайплайн для бота технической поддержки некой организации. В вашем распоряжении будут следующие источники знаний:

История возникновения и развития компании
История появления талисмана бородавочника Debug
Техническая документация платформы (каждая новая страница начинается с заголовка первого уровня)
Emoji De-escalation Protocol
Вакансии в AI HelpDesk
Обсуждения в Slack
Для простоты работы данные представлены в Markdown-документах.

Местонахождение данных: src/datasets/ai_helpdesk/data

Датасет с вопросами и эталонными ответами: src/datasets/ai_helpdesk/evaluation.csv



​
 

Простейший RAG-пайплайн
Начинать с чистого листа всегда сложно, поэтому вы можете опираться в своем пайплайне на рабочую заготовку, которую мы сейчас разберем.

Код: src/modules/evaluation/rag_pipelines/simple.py

Не удивляйтесь, что код находится в другом модуле.

class SimplePipeline:
    SYSTEM_PROMPT = Template(
        "You are a useful assistant. Use language of the user question for your entire response. "
        "Answer the user's question briefly using only contextual data."
        "\n\nContext (the ONLY source of truth):\n$context"
    )

    def __init__(self, llm: SyncOpenAILikeLLM, client: QdrantClient, dense_model: FastEmbedEmbeddingsModel):
        self._llm = llm
        self._client = client
        self._dense_model = dense_model
        self._collection_name = "simple_rag_eval"

    def load_data(self) -> None:
        ...

    def retrieve(self, query: str, top_k: int = 5) -> list[Document]:
        query_embedding = self._dense_model.embed_query(query)

        response = self._client.query_points(
            collection_name=self._collection_name,
            query=query_embedding,
            limit=top_k,
            with_payload=True,
            with_vectors=False,
        )
        return [Document(id=point.id, text=point.payload.pop("text"), metadata=point.payload) for point in response.points]

    def generate(self, query: str, top_k: int = 10) -> AIAnswer:
        documents = self.retrieve(query, top_k=top_k)
        context = "\n\n".join([doc.text for doc in documents])
        system_prompt = self.SYSTEM_PROMPT.substitute({"context": context})
        messages = [InputMessage(role="system", content=system_prompt), InputMessage(role="user", content=query)]
        return self._llm.generate_answer(messages)

В этом код реализован простой векторный поиск по эмбеддингам. Никакой предобработки запроса и реранжирования. Это придется сделать вам!

В качестве модели векторизации используется мультилингвальная nomic-embed-text.., так как основной язык документов это русский. Можете попробовать использовать модель по умолчанию и убедиться, что она не справляется с индексированием русскоязычных текстов.

llm = SyncOpenAILikeLLM(
    base_url=settings.llm.BASE_URL,
    api_key=settings.llm.API_KEY,
    model=settings.llm.MODEL,
    common_parameters={"temperature": 0},
)
client = QdrantClient(url="http://localhost:6333")
dense_model = FastEmbedEmbeddingsModel(model_name="nomic-ai/nomic-embed-text-v1.5-Q")

pipeline = SimplePipeline(llm, client, dense_model)

Я намеренно скрыл код метода load_data, так как его проще объяснить словами:

Сначала загружаются все документы из директории
Каждый документ разбивается по заголовку первого уровня, чтобы получить изолированные смысловые блоки
Каждый блок текста делится на перекрывающиеся чанки
В векторную базу данных попадают текст чанка, название файла и название заголовка первого уровня
Пример метаданных чанка:

{
  "text": "Официальный талисман AI HelpDesk — бородавочник по имени Debug — появился не в дизайн-студии, а в саванне.",
  "file": "debug.md",
  "heading": "История появления талисмана бородавочника Debug"
}

​


Что можно попробовать:
поиграться с разбиением текста на чанки (другие подходы, другие значения параметров)
другую модель векторизации, возможно, даже не через FastEmbed, а через transformers/ollama
поэкспериментировать с количеством чанков в выдаче и реранжированием
извлечение метаданных и их фильтрация
гибридный поиск, например, с BM25 или SPLADE
полнотекстовый поиск с настройкой под русский язык
иные архитектуры на основе векторного поиска
и многое другое, что придет к вам в голову

Почему стоит выполнить задание
В следующем модуле мы изучим оценку RAG-систем и вы сможете оценить, как работает ваш пайплайн на конкретных измеримых метриках.