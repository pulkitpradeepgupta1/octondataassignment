#!/usr/bin/env python3
"""
PDF Processing Pipeline using od-parse
=====================================

Technical Assignment Submission for OctonData
Author: Pulkit Gupta
Date: August 25, 2024

A configurable data pipeline for parsing PDF documents using od-parse library
with document classification, batch processing, and multiple output formats.
"""

import argparse
import csv
import json
import logging
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

import yaml

# Import od-parse basic functionality only
try:
    from od_parse import parse_pdf

    print("Basic od-parse imported successfully")
except ImportError as e:
    print(f"Error importing od-parse: {e}")
    print("Please install: git clone https://github.com/octondata/od-parse.git && cd od-parse && pip install -e .")
    exit(1)


@dataclass
class Config:
    """Pipeline configuration."""
    input_dir: str = "./input"
    output_dir: str = "./output"
    use_deep_learning: bool = True
    output_formats: List[str] = None
    log_level: str = "INFO"
    batch_size: int = 10

    def __post_init__(self):
        if self.output_formats is None:
            self.output_formats = ["json", "csv", "markdown"]


def _extract_text(parsed_data) -> str:
    """Extract text content from parsed data."""
    if isinstance(parsed_data, str):
        return parsed_data
    elif isinstance(parsed_data, dict):
        # Try different possible locations for text
        text_locations = ['text', 'content', 'extracted_text']
        for loc in text_locations:
            if loc in parsed_data:
                return str(parsed_data[loc])

        # Check nested parsed_data
        if 'parsed_data' in parsed_data and isinstance(parsed_data['parsed_data'], dict):
            for loc in text_locations:
                if loc in parsed_data['parsed_data']:
                    return str(parsed_data['parsed_data'][loc])

        # Fallback: convert entire dict to string
        text_str = str(parsed_data)
        if len(text_str) > 100:
            return text_str

    return ""


def _extract_tables(parsed_data) -> List:
    """Extract tables from parsed data."""
    if isinstance(parsed_data, dict):
        if 'tables' in parsed_data:
            return parsed_data['tables'] if isinstance(parsed_data['tables'], list) else []
        elif 'parsed_data' in parsed_data and isinstance(parsed_data['parsed_data'], dict):
            tables = parsed_data['parsed_data'].get('tables', [])
            return tables if isinstance(tables, list) else []
    return []


def _extract_forms(parsed_data) -> List:
    """Extract forms from parsed data."""
    if isinstance(parsed_data, dict):
        if 'forms' in parsed_data:
            return parsed_data['forms'] if isinstance(parsed_data['forms'], list) else []
        elif 'parsed_data' in parsed_data and isinstance(parsed_data['parsed_data'], dict):
            forms = parsed_data['parsed_data'].get('forms', [])
            return forms if isinstance(forms, list) else []
    return []


def _classify_document(text_content) -> tuple:
    """Simple document classification based on text content."""
    if not text_content:
        return 'unknown', 0.0

    text_lower = text_content.lower()

    # Check for common document types
    if any(word in text_lower for word in ['invoice', 'bill', 'amount due', 'total amount']):
        return 'invoice', 0.7
    elif any(word in text_lower for word in ['contract', 'agreement', 'terms and conditions']):
        return 'contract', 0.7
    elif any(word in text_lower for word in ['payslip', 'salary', 'pay slip', 'earnings', 'deductions']):
        return 'payslip', 0.8
    elif any(word in text_lower for word in ['resume', 'cv', 'curriculum vitae', 'experience', 'education']):
        return 'resume', 0.7
    elif any(word in text_lower for word in ['report', 'analysis', 'findings', 'conclusion']):
        return 'report', 0.6
    elif any(word in text_lower for word in ['form', 'application', 'submit', 'signature']):
        return 'form', 0.6

    return 'unknown', 0.0


class PDFPipeline:
    """Main PDF processing pipeline using od-parse."""

    def __init__(self, config: Config):
        self.config = config
        self.results = []
        self.stats = {"processed": 0, "failed": 0, "total_time": 0}
        self._setup_logging()
        self._setup_directories()

    def _setup_logging(self):
        """Setup logging configuration."""
        Path(self.config.output_dir).mkdir(parents=True, exist_ok=True)

        logging.basicConfig(
            level=getattr(logging, self.config.log_level),
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler(f"{self.config.output_dir}/pipeline.log")
            ]
        )
        self.logger = logging.getLogger(__name__)

    def _setup_directories(self):
        """Create necessary directories."""
        for directory in [self.config.input_dir, self.config.output_dir]:
            Path(directory).mkdir(parents=True, exist_ok=True)

    def discover_files(self) -> List[str]:
        """Find PDF files in input directory."""
        pdf_files = list(Path(self.config.input_dir).glob("*.pdf"))
        self.logger.info(f"Found {len(pdf_files)} PDF files")
        return [str(f) for f in pdf_files]

    def process_file(self, file_path: str) -> Dict[str, Any]:
        """Process a single PDF file."""
        start_time = datetime.now()
        file_name = Path(file_path).name

        try:
            self.logger.info(f"Processing: {file_name}")

            # Parse PDF using od-parse basic functionality
            if self.config.use_deep_learning:
                parsed_data = parse_pdf(file_path, use_deep_learning=True)
            else:
                parsed_data = parse_pdf(file_path)

            # Extract content
            text_content = _extract_text(parsed_data)
            tables = _extract_tables(parsed_data)
            forms = _extract_forms(parsed_data)

            # Simple document classification
            doc_type, confidence = _classify_document(text_content)

            # Create result
            result = {
                "file_name": file_name,
                "file_path": file_path,
                "success": True,
                "timestamp": datetime.now().isoformat(),
                "processing_time": (datetime.now() - start_time).total_seconds(),
                "file_size_bytes": Path(file_path).stat().st_size,
                "content": {
                    "text_length": len(text_content),
                    "text_preview": text_content[:200] + "..." if len(text_content) > 200 else text_content,
                    "tables_count": len(tables),
                    "forms_count": len(forms)
                },
                "classification": {
                    "document_type": doc_type,
                    "confidence": confidence
                },
                "raw_data": parsed_data if isinstance(parsed_data, dict) else {"text": str(parsed_data)}
            }

            self.stats["processed"] += 1
            self.logger.info(f"Success: {file_name} ({len(text_content)} chars, {doc_type})")
            return result

        except Exception as e:
            self.stats["failed"] += 1
            error_msg = str(e)
            self.logger.error(f"Failed: {file_name} - {error_msg}")
            return {
                "file_name": file_name,
                "file_path": file_path,
                "success": False,
                "error": error_msg,
                "timestamp": datetime.now().isoformat(),
                "processing_time": (datetime.now() - start_time).total_seconds(),
                "file_size_bytes": Path(file_path).stat().st_size if Path(file_path).exists() else 0
            }

    def save_results(self):
        """Save results in configured formats."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # JSON output
        if "json" in self.config.output_formats:
            json_file = f"{self.config.output_dir}/results_{timestamp}.json"
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "pipeline_info": {
                        "version": "1.0",
                        "od_parse_basic": True,
                        "deep_learning": self.config.use_deep_learning,
                        "timestamp": datetime.now().isoformat()
                    },
                    "pipeline_config": asdict(self.config),
                    "processing_stats": self.stats,
                    "results": self.results
                }, f, indent=2, default=str)
            self.logger.info(f"JSON saved: {json_file}")

        # CSV output
        if "csv" in self.config.output_formats:
            csv_file = f"{self.config.output_dir}/summary_{timestamp}.csv"
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    'file_name', 'success', 'document_type', 'confidence',
                    'text_length', 'tables_count', 'forms_count', 'file_size_mb',
                    'processing_time', 'error'
                ])
                writer.writeheader()
                for result in self.results:
                    writer.writerow({
                        'file_name': result['file_name'],
                        'success': result['success'],
                        'document_type': result.get('classification', {}).get('document_type', ''),
                        'confidence': result.get('classification', {}).get('confidence', 0),
                        'text_length': result.get('content', {}).get('text_length', 0),
                        'tables_count': result.get('content', {}).get('tables_count', 0),
                        'forms_count': result.get('content', {}).get('forms_count', 0),
                        'file_size_mb': result.get('file_size_bytes', 0) / (1024 * 1024),
                        'processing_time': result.get('processing_time', 0),
                        'error': result.get('error', '')
                    })
            self.logger.info(f"CSV saved: {csv_file}")

        # Markdown report
        if "markdown" in self.config.output_formats:
            md_file = f"{self.config.output_dir}/report_{timestamp}.md"
            self._generate_report(md_file)
            self.logger.info(f"Report saved: {md_file}")

    def _generate_report(self, file_path: str):
        """Generate Markdown report."""
        successful = [r for r in self.results if r['success']]
        failed = [r for r in self.results if not r['success']]

        # Document type statistics
        doc_types = {}
        total_text = 0
        total_tables = 0

        for result in successful:
            doc_type = result.get('classification', {}).get('document_type', 'unknown')
            doc_types[doc_type] = doc_types.get(doc_type, 0) + 1

            content = result.get('content', {})
            total_text += content.get('text_length', 0)
            total_tables += content.get('tables_count', 0)

        total_files = len(self.results)
        success_rate = (len(successful) / total_files * 100) if total_files > 0 else 0

        report = f"""# PDF Processing Pipeline Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Pipeline:** od-parse Basic Processing Pipeline  
**Technical Assignment:** OctonData

## System Configuration

| Feature | Status |
|---------|--------|
| od-parse Basic | Available |
| Deep Learning | {'Enabled' if self.config.use_deep_learning else 'Disabled'} |
| Document Classification | Heuristic-based |

## Processing Summary

| Metric | Value |
|--------|-------|
| **Total Files** | {total_files} |
| **Successfully Processed** | {len(successful)} |
| **Failed** | {len(failed)} |
| **Success Rate** | {success_rate:.1f}% |
| **Total Processing Time** | {self.stats['total_time']:.2f}s |
| **Total Text Extracted** | {total_text:,} characters |
| **Total Tables Found** | {total_tables} |

## Document Classification Results

"""

        if doc_types:
            for doc_type, count in sorted(doc_types.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / len(successful)) * 100 if successful else 0
                report += f"- **{doc_type.replace('_', ' ').title()}:** {count} documents ({percentage:.1f}%)\n"
        else:
            report += "- No documents classified\n"

        report += f"""

## Processing Details

### Successfully Processed Files ({len(successful)})
"""

        for result in successful:
            content = result.get('content', {})
            classification = result.get('classification', {})
            report += f"""
**{result['file_name']}**
- **Type:** {classification.get('document_type', 'Unknown')}
- **Confidence:** {classification.get('confidence', 0):.2f}
- **Text:** {content.get('text_length', 0):,} chars
- **Tables:** {content.get('tables_count', 0)}
- **Forms:** {content.get('forms_count', 0)}
- **Time:** {result.get('processing_time', 0):.2f}s
"""

        if failed:
            report += f"""

### Failed Files ({len(failed)})
"""
            for result in failed:
                report += f"- **{result['file_name']}:** {result.get('error', 'Unknown error')}\n"

        report += f"""

## Configuration Used

```yaml
{yaml.dump(asdict(self.config), default_flow_style=False)}
```

## Performance Metrics

- **Average processing time:** {(self.stats['total_time'] / max(len(self.results), 1)):.2f}s per file
- **Average text per document:** {(total_text / max(len(successful), 1)):,.0f} characters
- **Files with tables:** {sum(1 for r in successful if r.get('content', {}).get('tables_count', 0) > 0)} / {len(successful)}

---
*Generated by od-parse PDF Processing Pipeline*  
*Technical Assignment for OctonData - August 25, 2024*
"""

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(report)

    def run(self) -> Dict[str, Any]:
        """Execute the complete pipeline."""
        start_time = datetime.now()
        self.logger.info("Starting PDF processing pipeline")

        try:
            # Discover and process files
            files = self.discover_files()
            if not files:
                self.logger.warning("No PDF files found in input directory")
                return {"message": "No files found", "stats": self.stats}

            # Process files in batches
            for i in range(0, len(files), self.config.batch_size):
                batch = files[i:i + self.config.batch_size]
                batch_num = i // self.config.batch_size + 1
                self.logger.info(
                    f"Processing batch {batch_num}/{(len(files) - 1) // self.config.batch_size + 1}: {len(batch)} files")

                for file_path in batch:
                    result = self.process_file(file_path)
                    self.results.append(result)

            # Save results
            if self.results:
                self.save_results()

        except Exception as e:
            self.logger.error(f"Pipeline error: {e}")

        finally:
            self.stats['total_time'] = (datetime.now() - start_time).total_seconds()
            self.logger.info(f"Pipeline completed in {self.stats['total_time']:.2f}s")

        return {
            "total_files": len(self.results),
            "processed": self.stats["processed"],
            "failed": self.stats["failed"],
            "success_rate": (self.stats["processed"] / max(len(self.results), 1)) * 100,
            "total_time": self.stats['total_time'],
            "output_dir": self.config.output_dir
        }


def load_config(config_file: Optional[str] = None) -> Config:
    """Load configuration from file."""
    if config_file and Path(config_file).exists():
        try:
            with open(config_file, 'r') as f:
                if config_file.endswith('.yaml') or config_file.endswith('.yml'):
                    data = yaml.safe_load(f)
                else:
                    data = json.load(f)
            return Config(**data)
        except Exception as e:
            print(f"Error loading config: {e}, using defaults")
    return Config()


def create_sample_config():
    """Create sample configuration file."""
    config = Config()
    config_dict = asdict(config)
    config_dict['output_formats'] = ['json', 'csv', 'markdown']

    config_content = f"""# PDF Processing Pipeline Configuration
# Technical Assignment for OctonData using od-parse

# Directories
input_dir: "{config_dict['input_dir']}"
output_dir: "{config_dict['output_dir']}"

# od-parse Features
use_deep_learning: {config_dict['use_deep_learning']}

# Output Settings
output_formats: {config_dict['output_formats']}

# Processing Settings
batch_size: {config_dict['batch_size']}
log_level: "{config_dict['log_level']}"
"""

    with open('config.yaml', 'w') as f:
        f.write(config_content)
    print("Sample configuration created: config.yaml")


def main():
    parser = argparse.ArgumentParser(
        description="PDF Processing Pipeline using od-parse - Technical Assignment for OctonData [by Pulkit Gupta]",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --create-config              # Create sample configuration
  %(prog)s                              # Run with default settings
  %(prog)s --config config.yaml         # Use custom configuration
  %(prog)s --input ./docs --output ./results
  %(prog)s --deep-learning              # Enable AI features

Place PDF files in the input directory (default: ./input) and run the pipeline.
Results will be saved in JSON, CSV, and Markdown formats.
        """
    )

    parser.add_argument('--config', '-c', help='Configuration file path')
    parser.add_argument('--input', '-i', help='Input directory containing PDF files')
    parser.add_argument('--output', '-o', help='Output directory for results')
    parser.add_argument('--create-config', action='store_true', help='Create sample configuration file')
    parser.add_argument('--deep-learning', action='store_true', help='Enable deep learning features')
    parser.add_argument('--batch-size', type=int, help='Number of files to process per batch')
    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'], help='Set logging level')

    args = parser.parse_args()

    if args.create_config:
        create_sample_config()
        return

    # Load and configure
    config = load_config(args.config)
    if args.input:
        config.input_dir = args.input
    if args.output:
        config.output_dir = args.output
    if args.deep_learning:
        config.use_deep_learning = True
    if args.batch_size:
        config.batch_size = args.batch_size
    if args.log_level:
        config.log_level = args.log_level

    # Display startup information
    print("PDF Processing Pipeline using od-parse")
    print("=" * 50)
    print(f"Input: {config.input_dir}")
    print(f"Output: {config.output_dir}")
    print(f"Deep Learning: {'Enabled' if config.use_deep_learning else 'Disabled'}")
    print(f"Output Formats: {', '.join(config.output_formats)}")
    print("=" * 50)

    # Run pipeline
    pipeline = PDFPipeline(config)
    results = pipeline.run()

    # Display final results
    print(f"\nPROCESSING RESULTS:")
    print(f"Total Files: {results['total_files']}")
    print(f"Success: {results['processed']}")
    print(f"Failed: {results['failed']}")
    print(f"Success Rate: {results['success_rate']:.1f}%")
    print(f"Total Time: {results['total_time']:.2f}s")
    print(f"Output Directory: {results['output_dir']}")

    if results['processed'] > 0:
        print(f"\nPipeline completed successfully!")
        print(f"Check the Markdown report for detailed results")
    else:
        print(f"\nNo files were processed successfully")
        print(f"Check the log file for error details")


if __name__ == "__main__":
    main()
