pip install -r requirements.txt
pip install pyinstaller

pyinstaller --onefile --noconsole --name ExamClient src\exam_client\main.py
Write-Host "Built: dist\ExamClient.exe"
