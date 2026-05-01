# Prompt user for inputs and validate
while ($true) {
    $subject_code = Read-Host -Prompt "Enter subject code (e.g., 3160707)"
    # Validate: must be 7 digits
    if ($subject_code -match '^\d{7}$') {
        break
    } else {
        Write-Host "Invalid subject code. Please enter exactly 7 digits."
    }
}

while ($true) {
    $years_input = Read-Host -Prompt "Enter exam years (e.g., S2018, W2018, S2019)"
    
    # Check if input is not empty
    if ([string]::IsNullOrWhiteSpace($years_input)) {
        Write-Host "Year input cannot be empty. Please try again."
        continue
    }

    # Optional: Add more validation here if needed (e.g., format check)
    # For now, accept any non-empty string
    
    $years = $years_input
    break
}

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
