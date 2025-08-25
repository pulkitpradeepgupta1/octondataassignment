# PDF Processing Pipeline using od-parse

A configurable data pipeline for parsing and processing PDF documents using OctonData's od-parse library.

**Technical Assignment Submission for OctonData**  
**Author:** Pulkit Gupta  
**Date:** August 25, 2024

## Overview

This pipeline processes PDF documents using od-parse library with features including:

- PDF text extraction and parsing
- Document classification based on content analysis
- Batch processing capabilities
- Multiple output formats (JSON, CSV, Markdown)
- Configurable processing options
- Comprehensive logging and error handling

## Features

- **PDF Processing**: Uses od-parse for reliable PDF text extraction
- **Document Classification**: Heuristic-based classification for common document types
- **Batch Processing**: Processes multiple PDFs efficiently
- **Multiple Output Formats**:
    - JSON for complete processing data
    - CSV for tabular analysis
    - Markdown for human-readable reports
- **Configurable**: YAML-based configuration system
- **Logging**: Comprehensive logging with configurable levels
- **Error Handling**: Robust error handling and recovery

## Requirements

### System Requirements

- Python 3.8+
- Git (for od-parse installation)

### Python Dependencies

- od-parse (installed from source)
- PyYAML
- Standard library modules (json, csv, logging, pathlib, datetime)

## Installation

### 1. Install od-parse

Since od-parse is not available on PyPI, install from source:

```bash
# Clone the od-parse repository
git clone https://github.com/octondata/od-parse.git
cd od-parse

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install od-parse
pip install -e .

# Install additional dependencies
pip install PyYAML
```

### 2. Install System Dependencies (Optional for Advanced Features)

For enhanced PDF processing capabilities:

```bash
# macOS
brew install poppler tesseract openjdk

# Ubuntu/Debian
sudo apt-get install poppler-utils tesseract-ocr default-jdk

# Set Java environment variable
export JAVA_HOME=$(/usr/libexec/java_home)  # macOS
```

### 3. Setup Project

```bash
# Create project directory
mkdir pdf-pipeline
cd pdf-pipeline

# Copy the pipeline.py file to this directory
# Copy config.yaml file to this directory

# Create input directory and add PDF files
mkdir input
cp your_pdfs/*.pdf input/
```

## Usage

### Quick Start

```bash
# Create sample configuration
python pipeline.py --create-config

# Run pipeline with default settings
python pipeline.py

# View results
ls output/
```

### Command Line Options

```bash
python pipeline.py [OPTIONS]

Options:
  --config, -c PATH          Configuration file path
  --input, -i PATH           Input directory containing PDF files
  --output, -o PATH          Output directory for results
  --create-config            Create sample configuration file
  --deep-learning            Enable deep learning features
  --batch-size INT           Number of files to process per batch
  --log-level LEVEL          Set logging level (DEBUG, INFO, WARNING, ERROR)
  --help                     Show help message
```

### Configuration

The pipeline uses a YAML configuration file. Create one using:

```bash
python pipeline.py --create-config
```

Sample configuration:

```yaml
# PDF Processing Pipeline Configuration
input_dir: "./input"
output_dir: "./output"
use_deep_learning: true
output_formats: [ "json", "csv", "markdown" ]
batch_size: 10
log_level: "INFO"
```

## Examples

### Basic Processing

```bash
# Process all PDFs in ./input directory
python pipeline.py
```

### Custom Configuration

```bash
# Use custom directories and settings
python pipeline.py --input ./documents --output ./results --deep-learning
```

### With Configuration File

```bash
# Use custom configuration file
python pipeline.py --config my_config.yaml
```

## Output Files

The pipeline generates several output files:

### 1. JSON Results (`results_YYYYMMDD_HHMMSS.json`)

Complete processing results including:

- File metadata and processing statistics
- Extracted text content with previews
- Document classification results
- Raw od-parse output data
- Processing timestamps and performance metrics

### 2. CSV Summary (`summary_YYYYMMDD_HHMMSS.csv`)

Tabular summary with columns:

- file_name, success, document_type, confidence
- text_length, tables_count, forms_count
- file_size_mb, processing_time, error

### 3. Markdown Report (`report_YYYYMMDD_HHMMSS.md`)

Human-readable processing report with:

- Processing summary and statistics
- Document classification breakdown
- Individual file processing details
- Performance metrics and configuration used

### 4. Processing Log (`pipeline.log`)

Detailed processing logs with timestamps and error information.

## Document Classification

The pipeline includes heuristic-based document classification that identifies:

- **Invoice**: Documents containing billing information
- **Contract**: Legal agreements and contracts
- **Payslip**: Salary and payment documents
- **Resume**: CVs and resumes
- **Report**: Analysis and research documents
- **Form**: Application and form documents

Classification confidence scores indicate the reliability of the classification.

## Error Handling

The pipeline includes robust error handling:

- Individual file failures don't stop batch processing
- Detailed error logging with stack traces
- Failed files are reported in output with error messages
- Processing continues even with partial failures

## Troubleshooting

### Common Issues

**1. ImportError: No module named 'od_parse'**

- Ensure od-parse is installed from source
- Activate the correct virtual environment
- Check installation with: `python -c "from od_parse import parse_pdf"`

**2. No PDF files found**

- Verify PDF files are in the input directory
- Check file permissions
- Ensure files have .pdf extension

**3. Processing errors**

- Check log files for detailed error information
- Verify PDF files are not corrupted
- Try processing individual files to isolate issues

**4. System dependency errors**

- Install poppler: `brew install poppler` (macOS)
- Install tesseract: `brew install tesseract` (macOS)
- Set JAVA_HOME environment variable

### Performance Tips

- Use batch processing for large numbers of files
- Adjust batch size based on available memory
- Enable deep learning only when needed for accuracy
- Monitor log files for performance bottlenecks

## Project Structure

```
pdf-pipeline/
├── pipeline.py              # Main pipeline script
├── config.yaml              # Configuration file
├── README.md                # This documentation
├── input/                   # Input PDF files
├── output/                  # Processing results
│   ├── results_*.json       # Complete processing data
│   ├── summary_*.csv        # Tabular summary
│   ├── report_*.md          # Processing report
│   └── pipeline.log         # Processing logs
```

## Technical Details

### Architecture

- **Modular Design**: Separate components for parsing, classification, and output
- **Configurable Processing**: YAML-based configuration system
- **Error Recovery**: Graceful handling of processing failures
- **Batch Processing**: Efficient processing of multiple files

### Dependencies

- **od-parse**: Core PDF processing library
- **PyYAML**: Configuration file parsing
- **Standard Library**: Built-in Python modules for file handling, logging, CSV/JSON processing

### Performance

- Memory-efficient batch processing
- Configurable logging levels
- Processing time tracking and reporting
- Resource usage monitoring

## Contributing

This project was created for the OctonData technical assignment. For od-parse library issues, please refer to
the [official repository](https://github.com/octondata/od-parse).

## License

This project is provided as a technical assignment submission. The od-parse library is licensed under MIT License.

---

**Technical Assignment for OctonData**  
*Submission Date: August 25, 2024*  
*Library: od-parse - Enterprise PDF Processing*