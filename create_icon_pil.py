from PIL import Image, ImageDraw
import os

# 创建assets目录（如果不存在）
if not os.path.exists('assets'):
    os.makedirs('assets')

# 创建一个32x32的图标
icon_size = (32, 32)
icon = Image.new('RGBA', icon_size, (0, 0, 0, 0))
draw = ImageDraw.Draw(icon)

# 绘制一个蓝色的圆形背景
draw.ellipse((0, 0, 31, 31), fill=(0, 120, 212, 255))

# 绘制一个白色的对话气泡形状
draw.polygon([(8, 8), (24, 8), (24, 16), (20, 16), (20, 24), (16, 24), (16, 16), (8, 16)], fill=(255, 255, 255, 255))

# 绘制对话气泡中的线条
draw.line([(12, 12), (18, 12)], fill=(0, 0, 0, 255), width=2)
draw.line([(12, 18), (18, 18)], fill=(0, 0, 0, 255), width=2)

# 保存为ICO文件
icon.save('assets/app_icon.ico', format='ICO')

print("图标文件已创建: assets/app_icon.ico")
