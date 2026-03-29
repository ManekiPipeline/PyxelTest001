import asyncio
import datetime
import json
from pyxel_mcp.server import play_and_capture

today = datetime.date.today().strftime("%Y%m%d")

async def main():
    print("Capturing Title...")
    res = await play_and_capture("main.py", "[]", frames="10", scale=2)
    for item in res:
        if hasattr(item, 'data'):
            with open(f"{today}_title.png", "wb") as f:
                f.write(item.data)

    print("Capturing Breakout...")
    inputs_bb = [
        {"frame": 5, "keys": ["KEY_SPACE"]},
        {"frame": 10, "keys": []},
        {"frame": 20, "keys": ["KEY_SPACE"]},
        {"frame": 25, "keys": []}
    ]
    res_bb = await play_and_capture("main.py", json.dumps(inputs_bb), frames="40,80,120,160", scale=2, timeout=60)
    img_idx = 1
    for item in res_bb:
        if hasattr(item, 'data'):
            with open(f"{today}_breakout_0{img_idx}.png", "wb") as f:
                f.write(item.data)
            img_idx += 1

    print("Capturing Life Game...")
    inputs_life = [
        {"frame": 5, "keys": ["KEY_DOWN"]},
        {"frame": 10, "keys": []},
        {"frame": 15, "keys": ["KEY_SPACE"]},
        {"frame": 20, "keys": []},
        # クリックして[rnd]ボタンを押す (x=135, y=100)
        {"frame": 30, "keys": ["MOUSE_BUTTON_LEFT"], "mouse_x": 135, "mouse_y": 100},
        {"frame": 35, "keys": [], "mouse_x": 135, "mouse_y": 100}
    ]
    res_life = await play_and_capture("main.py", json.dumps(inputs_life), frames="50,100,150,200", scale=2, timeout=60)
    img_idx = 1
    for item in res_life:
        if hasattr(item, 'data'):
            with open(f"{today}_lifegame_0{img_idx}.png", "wb") as f:
                f.write(item.data)
            img_idx += 1

    print("All captures completed!")

if __name__ == "__main__":
    asyncio.run(main())
