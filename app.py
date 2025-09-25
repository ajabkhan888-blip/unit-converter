# app.py
# Simple Unit Converter for Hugging Face Spaces (Gradio)
import gradio as gr

# Unit dictionaries (factors convert unit -> base unit)
UNIT_FACTORS = {
    "Mass": {
        "g": 1.0,
        "kg": 1000.0,
        "mg": 0.001,
        "lb": 453.59237,
        "oz": 28.349523125,
    },
    "Length": {
        "m": 1.0,
        "cm": 0.01,
        "mm": 0.001,
        "km": 1000.0,
        "in": 0.0254,
        "ft": 0.3048,
        "yd": 0.9144,
        "mile": 1609.344,
    },
    "Volume": {
        "L": 1.0,
        "mL": 0.001,
        "cup": 0.2365882365,
        "pt": 0.473176473,
        "gal": 3.785411784,
    }
}

TEMP_UNITS = ["C", "F", "K"]
UNIT_CHOICES = {cat: list(units.keys()) for cat, units in UNIT_FACTORS.items()}
UNIT_CHOICES["Temperature"] = TEMP_UNITS
BASE_UNIT = {"Mass": "g", "Length": "m", "Volume": "L"}

def convert_temperature(value: float, from_u: str, to_u: str) -> str:
    # Convert input to Celsius first
    if from_u == "C":
        c = value
    elif from_u == "F":
        c = (value - 32.0) * 5.0 / 9.0
    elif from_u == "K":
        c = value - 273.15
    else:
        return "Unknown temperature unit."

    # Celsius to target
    if to_u == "C":
        out = c
    elif to_u == "F":
        out = c * 9.0 / 5.0 + 32.0
    elif to_u == "K":
        out = c + 273.15
    else:
        return "Unknown temperature unit."

    def pretty(n):
        if float(n).is_integer():
            return str(int(round(n)))
        s = f"{n:.10f}".rstrip('0').rstrip('.')
        return s

    explanation = f"{pretty(out)} {to_u}\n\nStep:\nConverted {pretty(value)} {from_u} → {pretty(out)} {to_u} via Celsius."
    return explanation

def convert(value, category, from_unit, to_unit):
    # Validate number (allow scientific notation in string)
    try:
        v = float(value)
    except Exception as e:
        return f"❗ Please enter a valid number. Error: {e}"

    if category == "Temperature":
        return convert_temperature(v, from_unit, to_unit)

    factors = UNIT_FACTORS.get(category)
    if not factors:
        return "Unknown category."

    if from_unit not in factors or to_unit not in factors:
        return "Unknown unit."

    # compute by ratio (safer and simpler)
    factor_from = factors[from_unit]
    factor_to   = factors[to_unit]
    result = v * (factor_from / factor_to)
    value_in_base = v * factor_from
    base = BASE_UNIT.get(category, "base")

    def pretty(n):
        if float(n).is_integer():
            return str(int(round(n)))
        s = f"{n:.10f}".rstrip('0').rstrip('.')
        return s

    explanation = (
        f"{pretty(result)} {to_unit}\n\n"
        "Step:\n"
        f"{pretty(v)} {from_unit} × ({factor_from} / {factor_to}) = {pretty(result)} {to_unit}\n"
        f"(equivalently: {pretty(v)} {from_unit} → {pretty(value_in_base)} {base})"
    )
    return explanation

# Build Gradio UI
with gr.Blocks(title="Simple Unit Converter") as demo:
    gr.Markdown("## Simple Unit Converter (Mass, Length, Volume, Temperature)\nRuns on Hugging Face Spaces using Gradio.")
    with gr.Row():
        category = gr.Dropdown(choices=list(UNIT_CHOICES.keys()), value="Mass", label="Category")
        from_unit = gr.Dropdown(label="From unit", choices=UNIT_CHOICES["Mass"], value=UNIT_CHOICES["Mass"][0])
        to_unit   = gr.Dropdown(label="To unit",   choices=UNIT_CHOICES["Mass"], value=UNIT_CHOICES["Mass"][1])
    value = gr.Textbox(label="Value to convert (e.g. 1, 2.5, 1e3)", value="1")
    btn = gr.Button("Convert")
    output = gr.Textbox(label="Result and steps", lines=6)

    def update_units(selected):
        choices = UNIT_CHOICES[selected]
        a = choices[0]
        b = choices[1] if len(choices) > 1 else choices[0]
        return gr.update(choices=choices, value=a), gr.update(choices=choices, value=b)

    category.change(fn=update_units, inputs=category, outputs=[from_unit, to_unit])
    btn.click(fn=convert, inputs=[value, category, from_unit, to_unit], outputs=output)

# On Hugging Face Spaces the app will run automatically when the repo is built.
if __name__ == "__main__":
    demo.launch()
