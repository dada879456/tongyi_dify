# TONGYI Plugin for Dify

A comprehensive Dify plugin that integrates Alibaba Cloud's Tongyi Qwen series of AI models, providing support for Large Language Models (LLM), Text Embedding, Rerank, Speech-to-Text, and Text-to-Speech capabilities.

## Overview

Tongyi Qwen, developed by Alibaba Cloud, is a sophisticated series of LLMs. It includes multiple variants, such as Qwen for text processing, Qwen-VL for vision-language tasks, and Qwen-Audio for audio understanding. The models are notable for their impressive scale, with the flagship Qwen-72B model featuring 72 billion parameters and trained on over 3 trillion tokens.

## Features

- **Large Language Models (LLM)**: Support for various Qwen models including Qwen, Qwen-VL, and Qwen-Audio
- **Text Embedding**: Multiple embedding models (v1-v4) for semantic search and similarity tasks
- **Rerank**: GTE rerank models for improving search relevance
- **Speech-to-Text**: Paraformer models for accurate speech recognition
- **Text-to-Speech**: 
  - Sambert voices: Configure the built-in `tts-1` model and pick any `sambert-*` timbre
  - CosyVoice voices: Choose `cosyvoice-v3-plus` or `cosyvoice-v3-flash`, both accept the same DashScope key and stream audio via the CosyVoice SDK

## Installation

### Via GitHub Repository

1. Open Dify platform and navigate to **Settings** -> **Plugin Management**
2. Click **Install from GitHub**
3. Enter the GitHub repository URL: `https://github.com/<your-username>/<repository-name>`
4. Select the version and package file
5. Click **Install**

### Manual Installation

1. Download or clone this repository
2. Package the plugin following the [Dify plugin packaging guide](https://github.com/langgenius/dify-docs/blob/main/zh-hans/plugins/publish-plugins/package-plugin-file-and-publish/README.md#da-bao-cha-jian)
3. Upload the package file through Dify's plugin management interface

## Configuration

After installation, you need to configure the plugin:

1. Get your API key from [Alibaba Cloud DashScope](https://bailian.console.aliyun.com/?apiKey=1#/api-key)
2. Navigate to **Settings** -> **Model Provider** in Dify
3. Find **TONGYI** in the provider list
4. Enter your API Key
5. Configure additional settings:
   - **Use International Endpoint**: Choose whether to use international endpoints
   - **Model Context Size**: Set the context size (default: 4096)
   - **Max Tokens**: Set the upper bound for max tokens (for LLM models)

## Usage Examples

### Using LLM Models

1. Create a new application or workflow in Dify
2. Select a Tongyi Qwen model from the model list
3. Configure the model parameters as needed
4. Start using the model in your application

### Using Text Embedding

1. In your application settings, select a Tongyi text embedding model
2. The model will automatically generate embeddings for your text inputs
3. Use embeddings for semantic search, similarity matching, or retrieval tasks

### Using Text-to-Speech

1. Select either `tts-1` (Sambert) or `cosyvoice-v3-plus`/`cosyvoice-v3-flash` (CosyVoice)
2. For Sambert models, choose your preferred timbre from `sambert-*` options
3. Input your text and generate speech output

## Supported Models

### LLM Models
- Various Qwen models (check the `models/llm/` directory for complete list)

### Text Embedding Models
- text-embedding-v1
- text-embedding-v2
- text-embedding-v3
- text-embedding-v4

### Rerank Models
- gte-rerank
- gte-rerank-v2

### Speech-to-Text Models
- paraformer-v1
- paraformer-v2

### Text-to-Speech Models
- tts-1 (Sambert)
- cosyvoice-v3-plus
- cosyvoice-v3-flash

## Requirements

- Python 3.12
- Dify Platform
- Alibaba Cloud DashScope API Key

## Dependencies

See `requirements.txt` for the complete list of dependencies.

## Version

Current version: 0.1.3

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

Please refer to the license file in the repository.

## Contact

For issues, questions, or contributions, please open an issue on the GitHub repository.

## Screenshot

![](_assets/tongyi_latest.png)
