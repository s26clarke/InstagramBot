from PIL import Image, ImageDraw, ImageFont

def create_text_rectangle_with_images(main_text,
                                      logo_path=None,
                                      subreddit_text=None,
                                      bottom_image_path=None,
                                      font_path=None,
                                      font_size=50,
                                      padding=20,
                                      radius=20,
                                      edge_color="white",
                                      fill_color="white",
                                      output_path="textbox.png",
                                      max_width=600,
                                      max_height=300):


    font_path = font_path or "arial.ttf"
    font = ImageFont.truetype(font_path, font_size)
    subreddit_font = font = ImageFont.truetype(font_path, font_size-10)

    dummy_img = Image.new("RGBA", (1, 1))
    draw = ImageDraw.Draw(dummy_img)

    # Load logo and bottom images
    logo = Image.open(logo_path).convert("RGBA") if logo_path else None
    logo_width, logo_height = logo.size if logo else (0, 0)
    bottom_img = Image.open(bottom_image_path).convert("RGBA") if bottom_image_path else None
    bottom_width, bottom_height = bottom_img.size if bottom_img else (0, 0)

    # Top section height
    top_height = max(logo_height, draw.textbbox((0, 0), subreddit_text or "", font=font)[3] if subreddit_text else 0)
    top_spacing = 10 if logo or subreddit_text else 0
    bottom_spacing = 20 if bottom_img else 0

    # Calculate available height for main text
    available_text_height = max_height - padding * 2 - top_height - top_spacing - bottom_height - bottom_spacing
    if available_text_height <= 0:
        raise ValueError("Not enough space for text with current max_height and images!")

    # Wrap text to fit max_width
    words = main_text.split()
    while True:
        lines = []
        line = ""  # Reset line for this wrapping attempt
        for word in words:
            test_line = f"{line} {word}".strip()
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] + 2 * padding > max_width:
                if line:
                    lines.append(line)
                line = word
            else:
                line = test_line
        lines.append(line)

        line_heights = [draw.textbbox((0, 0), l, font=font)[3] - draw.textbbox((0, 0), l, font=font)[1] for l in lines]
        total_text_height = sum(line_heights)
        if total_text_height <= available_text_height or font_size <= 10:
            break
        font_size -= 2
        font = ImageFont.truetype(font_path, font_size)

    # Determine image width
    line_widths = [draw.textbbox((0, 0), l, font=font)[2] - draw.textbbox((0, 0), l, font=font)[0] for l in lines]
    content_width = max(line_widths + [logo_width + 10 + draw.textbbox((0, 0), subreddit_text or "", font=font)[2] -
                                       draw.textbbox((0, 0), subreddit_text or "", font=font)[
                                           0] if logo or subreddit_text else 0])
    img_width = min(max_width, content_width + 2 * padding)
    img_height = min(max_height,
                     padding * 2 + top_height + top_spacing + total_text_height + bottom_spacing + bottom_height)

    # Create image
    img = Image.new("RGBA", (img_width, img_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded rectangle
    draw.rounded_rectangle((0, 0, img_width, img_height), radius=radius, fill=fill_color, outline=edge_color, width=3)

    # Draw logo and subreddit text
    current_y = padding
    if logo:
        logo_y = current_y
        img.paste(logo, (padding, logo_y), logo)
        if subreddit_text:
            subreddit_bbox = draw.textbbox((0, 0), subreddit_text, font=subreddit_font)
            text_x = padding + logo_width + 10
            text_y = logo_y + (logo_height - (subreddit_bbox[3] - subreddit_bbox[1])) // 2
            draw.text((text_x, text_y), subreddit_text, font=subreddit_font, fill="#383736")
        current_y += max(logo_height, (subreddit_bbox[3] - subreddit_bbox[1] if subreddit_text else 0)) + top_spacing

    # Draw main text left-aligned
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        line_height = bbox[3] - bbox[1]
        draw.text((padding, current_y), line, font=font, fill="black")
        current_y += line_height

    # Draw bottom image below main text
    if bottom_img:
        bottom_x = padding
        bottom_y = current_y + bottom_spacing
        img.paste(bottom_img, (bottom_x, bottom_y), bottom_img)

    # Save
    img.save(output_path)
    print(f"Saved image as {output_path}, font size: {font_size}")

