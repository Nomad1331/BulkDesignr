import flet as ft
import os
from PIL import Image, ImageDraw, ImageFont
import base64
import io

def main(page: ft.Page):
    page.title = "BulkDesignr"
    page.scroll = "auto"
    page.window_width = 600
    page.window_height = 850
    page.theme_mode = "light"

    # File pickers
    bg_image_picker = ft.FilePicker()
    text_file_picker = ft.FilePicker()
    font_file_picker = ft.FilePicker()

    # UI elements
    bg_image_path = ft.TextField(label="Background Image", read_only=True)
    quote_file_path = ft.TextField(label="Content File (.txt)", read_only=True)
    font_file_path = ft.TextField(label="Font File (.ttf or .otf)", read_only=True)
    font_size_slider = ft.Slider(min=20, max=100, divisions=8, value=60, label="Font Size")
    status_text = ft.Text("Select files and click Generate")

    color_dropdown = ft.Dropdown(
        label="Text Color",
        value="black",
        options=[
            ft.dropdown.Option("Black"),
            ft.dropdown.Option("White"),
            ft.dropdown.Option("Red"),
            ft.dropdown.Option("Blue"),
            ft.dropdown.Option("Green"),
            ft.dropdown.Option("Yellow"),
        ],
    )

    preview_image = ft.Image(width=360, height=450)

    output_folder = os.path.join(os.getcwd(), "output")
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    def pick_bg_image(e):
        page.overlay.append(bg_image_picker)
        bg_image_picker.pick_files(allow_multiple=False)

    def pick_quote_file(e):
        page.overlay.append(text_file_picker)
        text_file_picker.pick_files(allow_multiple=False)

    def pick_font_file(e):
        page.overlay.append(font_file_picker)
        font_file_picker.pick_files(allow_multiple=False)

    def on_bg_image_result(e: ft.FilePickerResultEvent):
        if e.files:
            bg_image_path.value = e.files[0].path
            page.update()
            generate_preview()

    def on_text_file_result(e: ft.FilePickerResultEvent):
        if e.files:
            quote_file_path.value = e.files[0].path
            page.update()
            generate_preview()

    def on_font_file_result(e: ft.FilePickerResultEvent):
        if e.files:
            font_file_path.value = e.files[0].path
            page.update()
            generate_preview()

    def generate_preview(e=None):
        if not bg_image_path.value or not quote_file_path.value:
            status_text.value = "Please upload background and content file first."
            page.update()
            return

        font_path = font_file_path.value if font_file_path.value else None
        text_color = color_dropdown.value if color_dropdown.value else "black"
        font_size = int(font_size_slider.value)

        try:
            with open(quote_file_path.value, "r", encoding="utf-8") as f:
                first_line = f.readline().strip()
                if not first_line:
                    status_text.value = "Content file is empty."
                    page.update()
                    return
        except Exception as ex:
            status_text.value = f"Error reading content: {ex}"
            page.update()
            return

        try:
            img = Image.open(bg_image_path.value).convert("RGB")
            img = img.resize((1080, 1350))  # 4:5 aspect ratio
            draw = ImageDraw.Draw(img)

            if font_path:
                font = ImageFont.truetype(font_path, font_size)
            else:
                font = ImageFont.truetype("arial.ttf", font_size)

            max_width = img.width - 100  # 50px margin each side
            words = first_line.split()
            lines_to_draw = []
            current_line = ""

            for word in words:
                test_line = current_line + " " + word if current_line else word
                test_width = draw.textbbox((0, 0), test_line, font=font)[2]

                if test_width <= max_width:
                    current_line = test_line
                else:
                    lines_to_draw.append(current_line)
                    current_line = word

            if current_line:
                lines_to_draw.append(current_line)

            total_text_height = len(lines_to_draw) * (font_size + 10)
            y_start = (img.height - total_text_height) // 2

            for line in lines_to_draw:
                line_width = draw.textbbox((0, 0), line, font=font)[2]
                x = (img.width - line_width) // 2
                draw.text((x, y_start), line, font=font, fill=text_color)
                y_start += font_size + 10

            buffered = io.BytesIO()
            img.save(buffered, format="JPEG")
            img_bytes = buffered.getvalue()
            img_str = base64.b64encode(img_bytes).decode()

            preview_image.src_base64 = img_str
            status_text.value = "Preview generated."
        except Exception as ex:
            status_text.value = f"❌ Error generating preview: {ex}"

        page.update()

    def generate_images(e):
        if not bg_image_path.value or not quote_file_path.value:
            status_text.value = "Please upload both background and content file."
            page.update()
            return

        font_path = font_file_path.value if font_file_path.value else None
        text_color = color_dropdown.value if color_dropdown.value else "black"
        font_size = int(font_size_slider.value)

        try:
            with open(quote_file_path.value, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f if line.strip()]
        except Exception as ex:
            status_text.value = f"Error reading content: {ex}"
            page.update()
            return

        try:
            for i, text in enumerate(lines):
                img = Image.open(bg_image_path.value).convert("RGB")
                img = img.resize((1080, 1350))  # 4:5 aspect ratio
                draw = ImageDraw.Draw(img)

                if font_path:
                    font = ImageFont.truetype(font_path, font_size)
                else:
                    font = ImageFont.truetype("arial.ttf", font_size)

                max_width = img.width - 100  # 50px margin on each side
                words = text.split()
                lines_to_draw = []
                current_line = ""

                for word in words:
                    test_line = current_line + " " + word if current_line else word
                    test_width = draw.textbbox((0, 0), test_line, font=font)[2]

                    if test_width <= max_width:
                        current_line = test_line
                    else:
                        lines_to_draw.append(current_line)
                        current_line = word

                if current_line:
                    lines_to_draw.append(current_line)

                total_text_height = len(lines_to_draw) * (font_size + 10)
                y_start = (img.height - total_text_height) // 2

                for line in lines_to_draw:
                    line_width = draw.textbbox((0, 0), line, font=font)[2]
                    x = (img.width - line_width) // 2
                    draw.text((x, y_start), line, font=font, fill=text_color)
                    y_start += font_size + 10

                output_path = os.path.join(output_folder, f"quote_{i+1}.jpg")
                img.save(output_path)

            status_text.value = f"✅ Generated {len(lines)} images in /output"
        except Exception as ex:
            status_text.value = f"❌ Error: {ex}"
        page.update()

    # Set picker events
    bg_image_picker.on_result = on_bg_image_result
    text_file_picker.on_result = on_text_file_result
    font_file_picker.on_result = on_font_file_result

    # Add pickers to overlay
    page.overlay.extend([bg_image_picker, text_file_picker, font_file_picker])

    # Add event handlers to update preview live on slider or color change
    font_size_slider.on_change = generate_preview
    color_dropdown.on_change = generate_preview

    # Layout
    page.add(
        ft.Text("🧩 BulkDesignr", size=30, weight="bold"),
        ft.Divider(),

        ft.Text("1. Upload your background image:"),
        ft.Row([bg_image_path, ft.ElevatedButton("Browse", on_click=pick_bg_image)]),

        ft.Text("2. Upload your content file (.txt):"),
        ft.Row([quote_file_path, ft.ElevatedButton("Browse", on_click=pick_quote_file)]),

        ft.Text("3. (Optional) Upload a font file (.ttf or .otf):"),
        ft.Row([font_file_path, ft.ElevatedButton("Browse", on_click=pick_font_file)]),

        ft.Text("4. Choose font size:"),
        font_size_slider,

        ft.Text("5. Choose text color:"),
        color_dropdown,

        ft.ElevatedButton("Preview Image", on_click=generate_preview, bgcolor="blue", color="white"),

        ft.Divider(),

        ft.Text("Preview:", size=20),
        preview_image,

        ft.Divider(),

        ft.ElevatedButton("Generate Images", on_click=generate_images, bgcolor="green", color="white"),

        ft.Divider(),
        status_text
    )

ft.app(target=main)
