import requests
import json

BASE_URL = "http://127.0.0.1:5001"

print("=" * 60)
print("测试人脸识别与检索系统")
print("=" * 60)

print("\n【步骤 1】上传原图 (original.jpg)")
print("-" * 60)
with open("f:\\aicode\\face_and_search\\original.jpg", "rb") as f:
    files = {"images": ("original.jpg", f, "image/jpeg")}
    response = requests.post(f"{BASE_URL}/upload_batch", files=files)
    
print(f"状态码: {response.status_code}")
print(f"响应内容: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

print("\n【步骤 2】人脸检索 (face1.png)")
print("-" * 60)
with open("f:\\aicode\\face_and_search\\face1.png", "rb") as f:
    files = {"image": ("face1.png", f, "image/png")}
    response = requests.post(f"{BASE_URL}/search_face", files=files)
    
print(f"状态码: {response.status_code}")
print(f"响应内容: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
