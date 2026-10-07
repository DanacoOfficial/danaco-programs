import gradio as gr
def brutto(netto: float, stawka: int) -> str:
    vat = round(netto * stawka / 100, 2)
    return f"VAT {vat:.2f} zł, brutto {netto + vat:.2f} zł"
demo = gr.Interface(fn=brutto, inputs=[gr.Number(label="Netto [zł]", value=100), gr.Dropdown([23, 8, 5, 0], value=23, label="Stawka VAT [%]")],
                    outputs=gr.Textbox(label="Wynik"), title="Kalkulator VAT", flagging_mode="never")
if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=14120, share=False, inbrowser=False)
