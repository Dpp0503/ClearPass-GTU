from mcp.server.fastmcp import FastMCP
import fitz  # PyMuPDF

# Initialize FastMCP server
mcp = FastMCP("PDF Reader")

@mcp.tool()
def read_pdf(file_path: str) -> str:
    """Reads and extracts text from a PDF file.
    
    Args:
        file_path: Absolute path to the PDF file on the local file system.
    """
    try:
        # Open the PDF file
        doc = fitz.open(file_path)
        text = ""
        
        # Extract text from each page
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text += f"--- Page {page_num + 1} ---\n"
            text += page.get_text() + "\n\n"
            
        return text
    except Exception as e:
        return f"Error reading PDF: {e}"

@mcp.tool()
def get_pdf_metadata(file_path: str) -> str:
    """Gets the metadata (author, title, page count) of a PDF file.
    
    Args:
        file_path: Absolute path to the PDF file.
    """
    try:
        doc = fitz.open(file_path)
        metadata = doc.metadata
        metadata['page_count'] = len(doc)
        
        info = []
        for key, value in metadata.items():
            if value:
                info.append(f"{key}: {value}")
        return "\n".join(info)
    except Exception as e:
        return f"Error getting metadata: {e}"

if __name__ == "__main__":
    # Run the server using Standard Input/Output (stdio), which is required for MCP
    mcp.run()
