from PIL import Image, ImageDraw

img = Image.new("RGB", (400, 200), color="lightblue")
d = ImageDraw.Draw(img)
d.text((50, 80), "Hello MCP", fill="black")
d.rectangle([10, 10, 390, 190], outline="red", width=3)
img.save("test.png")
print("test.png 생성 완료")
