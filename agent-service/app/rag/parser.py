"""
【文件作用】：PDF 文档文本提取与智能切片 (Parser & Chunking)
【核心技术】：PyMuPDF (fitz) + RecursiveCharacterTextSplitter
"""

import fitz # PyMuPDF库，用于解析pdf文档
from langchain_text_splitters import RecursiveCharacterTextSplitter

def parse_pdf_and_split(file_bytes:bytes,chunk_size:int = 300,
                        chunk_overlap:int = 50) -> list[str]:
    """
    【功能】：解析 PDF 文档并切片
    【参数】：file_bytes: PDF 文件的二进制数据
            chunk_size: 每个文本块的最大字数
            chunk_overlap: 每个相邻文本块之间的重叠字数（防止句子从中间被切断）
    """
    # 1. 解析 PDF 文档
    doc = fitz.open("pdf", file_bytes)
    full_text = ""

    # 2. 提取每一页的文本
    for page in doc:
        full_text += page.get_text() + "\n"

    # 3. 使用LangChain的递归字符文本切片器
    # 按照\n\n按照 \n\n, \n, "。" 等自然分隔符优先切分，保证语义完整
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", "。", "！", "？"]
    )

    # 4. 执行切片，返回字符串数组
    chunks = text_splitter.split_text(full_text)
    return chunks