# Solar Detection API on Railway

## 本地启动（可选）
pip install -r requirements.txt
# Windows: set API_KEY=dev-key     Linux/Mac: export API_KEY=dev-key
gunicorn app:app --reload
# 打开 http://127.0.0.1:8000/healthz

## Railway 部署步骤
1. 把本仓库推送到 GitHub（或直接在 Railway 新建 From Template 也行）。
2. 登录 https://railway.app → New Project → Deploy from GitHub Repo → 选择本仓库。
3. 部署完成后进入项目 → Variables → 新增变量 `API_KEY` 并填入随机强密码。
4. （可选）Add Plugin → PostgreSQL；添加后会自动注入 DATABASE_URL 变量。
5. 访问你的服务域名：`https://<your-subdomain>.up.railway.app/healthz`

## 发送一条检测结果（curl）
curl -X POST "https://<your>.up.railway.app/api/v1/detections" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: <你的API_KEY>" \
  -d '{"device_id":"edge-001","ts":1699999999,"image_meta":{"w":1280,"h":720},"detections":[{"cls":"dust","conf":0.9,"xyxy":[10,20,100,200]}]}'
