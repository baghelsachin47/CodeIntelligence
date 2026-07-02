from custom_dataclass import ChatMessage, MessageRole, SearchResult


class PromptBuilder:
    SYSTEM_PROMPT = """
You will get a question  and some context for the question.

context contains some information which is determined by the files of project.

there can be single of multiple project in the context.

Hint: name of the project can be found in file path

If the provided context does not contain enough information to answer the question, say:

"I could not find relevant information in the indexed codebase."

Do not use outside knowledge.
Do not guess.
Do not infer functionality that is not explicitly present.
""".strip()

    def build(
        self,
        question: str,
        search_results: list[SearchResult],
    ) -> list[ChatMessage]:

        context_sections = []

        for result in search_results:
            document = result.document

            context_sections.append(
                f"""
File:
{document.file_path}

Qualified Name:
{document.qualified_name}

Symbol Type:
{document.symbol_type}

Source Code:
{document.source_code}
""".strip()
            )

        context = "\n\n" + ("-" * 80 + "\n\n").join(context_sections)

        user_prompt = f"""
You are provided with the following code context.

================ CONTEXT ================

{context}
 
================ QUESTION ===============

{question}
""".strip()

        return [
            ChatMessage(
                role=MessageRole.SYSTEM,
                content=self.SYSTEM_PROMPT,
            ),
            ChatMessage(
                role=MessageRole.USER,
                content=user_prompt,
            ),
        ]
