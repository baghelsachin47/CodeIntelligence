import gradio as gr

from codeintelligence import CodeIntelligenceApp


class GradioUI:
    def __init__(self, app: CodeIntelligenceApp):
        self._app = app

    def build(self) -> gr.Blocks:
        with gr.Blocks(
            title="Enterprise Code Intelligence", theme=gr.themes.Soft()
        ) as demo:
            gr.Markdown(
                """
                # 🧠 Enterprise Code Intelligence Engine
                Semantic Search • RAG • Incremental Indexing
                """
            )

            with gr.Group():
                gr.Markdown("## Project")

                project_path = gr.Textbox(
                    label="Project Directory", placeholder="D:\\DEV", interactive=False
                )

                index_button = gr.Button("Index Project", variant="primary")

                indexing_status = gr.Textbox(
                    label="Indexing Status", interactive=False, lines=3
                )

            with gr.Group():
                gr.Markdown("## Ask Questions")

                question = gr.Textbox(
                    label="Question",
                    placeholder="Where is authentication implemented?",
                    lines=2,
                )

                ask_button = gr.Button("Ask", variant="primary")

                answer = gr.Textbox(label="Answer", lines=16, interactive=False)

                index_button.click(fn=self.index_project, outputs=indexing_status)

                ask_button.click(fn=self.ask_question, inputs=question, outputs=answer)

            return demo

    def index_project(self) -> str:
        return self._app.index()

    def ask_question(self, question: str) -> str:

        answer = self._app.ask(question)

        return answer
