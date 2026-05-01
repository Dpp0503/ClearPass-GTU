$subject_code = "3160707"
$years = "S2018, W2018, S2019, W2019, S2020, W2020, S2021, W2021, S2022, W2022, S2023, W2023, S2024, W2024, S2025, W2025, S2026"

Write-Host "Activating virtual environment..."
& .\scripts\Scripts\activate

Write-Host "Running download.py..."
# We can pipe the inputs to download.py
Write-Output "$subject_code`n$years" | python pdf_mcp_server/download.py

Write-Host "Running extract.py..."
python pdf_mcp_server/extract.py $subject_code

Write-Host "Running parser.py..."
python pdf_mcp_server/parser.py $subject_code

Write-Host "Running text_normalization.py..."
python pdf_mcp_server/text_normalization.py $subject_code

Write-Host "Running semantics.py..."
python pdf_mcp_server/semantics.py $subject_code

Write-Host "Running bot.py..."
python pdf_mcp_server/bot.py $subject_code

Write-Host "Pipeline completed successfully!"
