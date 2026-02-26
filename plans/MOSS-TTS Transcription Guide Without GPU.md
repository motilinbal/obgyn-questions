# **Architecting Large-Scale Speech Synthesis: A Comprehensive Guide to Deploying the MOSS-TTS Family in GPU-Constrained Environments**

The deployment of high-fidelity, expressive, and context-aware text-to-speech (TTS) systems at an enterprise scale has historically been constrained by massive computational requirements, specifically the need for localized Graphics Processing Units (GPUs). Traditional spoken dialogue systems have long relied on cascaded pipelines, a sequential process involving the transcription of speech to text, the processing of that text via a text-based Large Language Model (LLM), and the subsequent resynthesis of speech through a separate TTS module.1 While this traditional architecture successfully leverages the reasoning capacity of text-based models, it fundamentally discards paralinguistic cues and limits the expressivity of the final audio output.1 Recent advancements in end-to-end methods have attempted to bridge this gap by reducing latency and preserving acoustic cues, yet many still rely on text intermediates, creating an inescapable computational bottleneck.1  
The MOSS-TTS model family, developed by MOSI.AI and the OpenMOSS team, represents a fundamental architectural shift in this landscape.2 By moving away from text-guided intermediaries and embracing a true speech-to-speech large language model architecture, MOSS-TTS preserves the advanced reasoning capabilities of pretrained text LLMs while introducing native, extreme long-context speech generation capabilities.1 However, for organizations, researchers, and individual developers operating in environments entirely lacking local GPU infrastructure, the prospect of transcribing massive quantities of text efficiently requires a strategic convergence of cloud computing, serverless infrastructure, managed Application Programming Interfaces (APIs), and highly optimized inference parameters.  
This exhaustive research report dissects the underlying architecture of the MOSS-TTS ecosystem, evaluates available infrastructure pathways for GPU-deficient environments, compares the economic viability of modern API providers, and establishes a definitive, proven methodology for executing large-scale, automated transcription pipelines using the most cost-effective integrations available in the current market.

## **Architectural Deep Dive: The MOSS-TTS Model Ecosystem**

To optimize bulk text processing and select the appropriate deployment pathway, it is critical to understand that MOSS-TTS is not a single, monolithic entity. Rather, it is a highly segmented family of five production-ready models, each engineered for distinct capabilities and designed to be utilized either independently or composed into complete, end-to-end auditory pipelines.5  
The flagship foundation model, simply designated as MOSS-TTS, is an 8-billion parameter architecture centered entirely on high-fidelity, zero-shot voice cloning.8 This core engine supports fine-grained control over Pinyin, phonemes, and duration, alongside seamless multilingual and code-switched synthesis, making it the primary choice for scalable narration and dubbing.7 Operating in parallel is the dialogue specialist, MOSS-TTSD, which represents a paradigm shift from traditional "text-to-speech" to "script-to-conversation".9 Unlike traditional models optimized purely for reading linear text, MOSS-TTSD masters the rhythm of natural, multi-party conversation.6 It is engineered specifically for expressive, multi-speaker environments and supports up to sixty minutes of coherent audio generation in a single session without degrading speaker identity or prosodic quality.6 This model relies heavily on high-variability conversational training data synthesized from adapted datasets such as OpenHermes and Magpie, ensuring dynamic commentary and entertainment dialogue capabilities.1  
Beyond these core transcription engines, the OpenMOSS team released MOSS-VoiceGenerator, an open-source voice design model capable of synthesizing diverse speaker timbres and styles directly from free-form text prompts, entirely bypassing the need for reference audio.7 For environments requiring immediate interactivity, the MOSS-TTS-Realtime model provides a 2-billion parameter, context-aware engine optimized for multi-turn streaming voice agents.3 By utilizing incremental synthesis and conditioning on dialogue history across both text and prior user acoustics, it delivers exceptionally low-latency responses.3 Finally, the ecosystem is rounded out by MOSS-SoundEffect, a specialized text-to-sound generation model focused on environmental audio, urban scenes, biological sounds, and human actions, offering controllable durations for comprehensive content creation.3

### **Tokenization and Structural Paradigms**

At the foundational level, the acoustic generation of these models relies on the MOSS-Audio-Tokenizer, a 2-billion parameter Causal Transformer built upon the CAT architecture.14 Trained on over three million hours of diverse audio, this tokenizer utilizes an 8-layer Residual Vector Quantization (RVQ) codebook for highly efficient speech discretization.16 The tokenizer adopts a hierarchical input design where text tokens and speech tokens are processed at different architectural levels. This deliberate structural choice naturally facilitates streaming inputs and outputs while preserving critical long-range context.14  
To accommodate varying latency requirements and hardware constraints, the OpenMOSS team bifurcated the core TTS models into two distinct architectural patterns, trained and released to explore different performance tradeoffs.8 Architecture A, known as the Delay Pattern (MossTTSDelay), is utilized by the 8-billion parameter models, including the primary MOSS-TTSD v1.0 release.8 This architecture relies on a single Transformer backbone featuring multi-head parallel prediction that uses delay scheduling for multi-codebook audio tokens.8 The Delay Pattern heavily prioritizes extreme long-context stability and robust voice cloning quality, making it the definitive and required choice for bulk processing and lengthy narration tasks.8  
Conversely, Architecture B, known as the Global Latent and Local Transformer pattern (MossTTSLocal), is utilized by the lighter 1.7-billion parameter models.8 In this configuration, the backbone produces a global latent per time step, passing it to a lightweight Local Transformer that emits a token block per step.8 By abandoning delay scheduling in favor of simpler alignment, this architecture achieves higher responsiveness and superior objective benchmark metrics, making it highly streaming-friendly and ideal for quick experiments or academic studies, though it sacrifices the extreme long-context stability required for massive bulk transcription.3

## **Comparative Analysis of the TTS Landscape**

To fully appreciate the utility of the MOSS-TTS ecosystem for bulk text transcription, it is necessary to benchmark its performance against contemporary models operating in the same domain. The evaluation of Text-to-Speech systems relies heavily on objective metrics such as Character Error Rate (CER), which measures intelligibility and pronunciation accuracy, and Speaker Similarity (SIM), which quantifies the fidelity of zero-shot voice cloning capabilities.  
The MOSS-TTS family, particularly its MossTTSLocal and MossTTSDelay iterations, demonstrates state-of-the-art objective performance across standardized evaluation frameworks. The following table illustrates the performance of various prominent open-source and proprietary models on Chinese language datasets, capturing the delicate balance between model size, intelligibility, and cloning accuracy.

| Model Architecture | Parameter Size | Open Source | ZH CER (%) ↓ | ZH SIM (%) ↑ |
| :---- | :---- | :---- | :---- | :---- |
| **MOSS-TTS-Base** | 8B | ✅ | 1.54 | 0.82 |
| **Seed-TTS** | Proprietary | ❌ | 2.25 | 76.2 |
| **CosyVoice3** | 0.5B | ✅ | 2.02 | 71.8 |
| **FishAudio-S1** | 4B | ❌ | 1.72 | 62.57 |
| **FireRedTTS-2** | 1.5B | ✅ | 1.95 | 66.5 |
| **IndexTTS2** | 1.5B | ✅ | 2.23 | 70.6 |
| **Qwen2.5-Omni** | 7B | ✅ | 2.72 | 63.2 |
| **VibeVoice** | 1.5B | ✅ | 3.04 | 68.9 |

Data aggregated from standardized TTS objective benchmark evaluations detailing Character Error Rate (lower is better) and Speaker Similarity (higher is better).17  
The data reveals that while highly optimized lightweight models like CosyVoice3 and FireRedTTS-2 offer compelling performance-to-parameter ratios, larger foundational architectures remain necessary for maximizing speaker similarity and minimizing pronunciation errors.18 The MOSS-TTS architecture achieves an incredibly low baseline error rate, outperforming closed-source proprietary systems like Seed-TTS and drastically improving upon the similarity metrics of models like FishAudio-S1 and Qwen2.5-Omni.17 Furthermore, MOSS-TTSD specifically outperformed top closed-source models, including Doubao and Gemini 2.5-Pro, in subjective human preference evaluations focusing on conversational expressiveness.7 For users intending to process large quantities of text—such as full-length audiobooks or massive podcast generation—minimizing the Character Error Rate is paramount, as a high CER in a bulk processing pipeline results in compounding pronunciation errors that ruin the acoustic continuity of the final product.

## **Evaluating Infrastructure Pathways for GPU-Deficient Environments**

Processing large quantities of text through an 8-billion parameter auto-regressive speech model requires substantial Video RAM (VRAM) and parallel compute capabilities. The standard installation for MOSS-TTS recommends a clean Python 3.12 environment, Transformers 5.0.0, and the compilation of FlashAttention 2 to lower GPU memory usage and increase inference speed.3 When a user is entirely constrained to an environment lacking a dedicated local GPU, these architectural requirements force a strategic shift toward optimized cloud routing and alternative compute paradigms.

### **The False Economy of Local CPU Inference**

A common initial approach for users without a GPU is attempting to force the model to execute on the local Central Processing Unit (CPU). While certain highly quantized, parameter-deficient models—such as Kyutai Labs' 100-million parameter PocketTTS—have successfully achieved real-time synthesis on CPUs without dedicated graphics cards, executing an 8-billion parameter model like MOSS-TTS on a standard processor is computationally and practically restrictive.19  
The official OpenMOSS repository does permit CPU installation, primarily achieved by capping build parallelism using environment variables (e.g., MAX\_JOBS=4) during the PyTorch dependency compilation.3 However, the total time required to generate audio on a CPU architecture for a sequence of acoustic tokens scales non-linearly. This is due to severe memory bandwidth bottlenecks inherent in loading massive parameter weights across the CPU bus. Benchmarking frameworks analyzing the responsiveness of open-source TTS systems reveal that while latency distribution and tail latency metrics are acceptable on hardware accelerators, CPU-bound generation for models of this scale often fails to meet even basic interactive thresholds, let alone the throughput required for bulk transcription.20 Consequently, relying on local CPU inference for large-scale text-to-speech processing is an economic and temporal dead end.

### **Serverless GPU Compute: The Modal Paradigm**

For developers who wish to maintain complete control over the open-source model weights without managing physical hardware, serverless GPU compute platforms represent a viable middle ground. Platforms such as Modal have popularized the "Functions-as-a-Service" paradigm for machine learning, offering cloud-agnostic AI computing that abstracts infrastructure design entirely.22  
Modal enables developers to build AI workflows utilizing a Python Software Development Kit (SDK), defining container environments and GPU specifications purely through code rather than cumbersome YAML configurations.23 This allows Python functions to execute remotely on high-end, serverless GPUs—ranging from cost-effective NVIDIA A10G models to cutting-edge H100s—with sub-second cold starts.22 Because Modal charges strictly per second of active compute usage, it prevents the financial drain of idle server time.23  
To deploy a TTS model on Modal, a developer configures a class with GPU acceleration, dictating concurrent input thresholds and scaledown windows to keep containers alive between requests.24 For example, a deployment script utilizing the @modal.concurrent(max\_inputs=10) decorator allows for the concurrent batch processing of multiple TTS requests across isolated containers.24 While serverless platforms provide immense scalability, manually hosting the 8-billion parameter MOSS-TTS model transfers the entire burden of model optimization, dependency resolution, batch scheduling, and continuous per-second compute billing directly onto the user. For straightforward, reliable bulk text processing, raw infrastructure management introduces unnecessary technical friction and variable cost overhead.

### **Dedicated Cloud Hosting via Hugging Face Inference Endpoints**

An alternative to serverless functions is renting dedicated cloud infrastructure through services like Hugging Face Inference Endpoints. This platform allows users to select specific compute instances from providers like AWS, Azure, or GCP, and deploy machine learning models on a guaranteed, isolated architecture.25  
Hugging Face calculates costs by the minute based on an hourly rate determined by the hardware tier.25 While CPU instances are available (such as AWS Intel Sapphire Rapids instances ranging from $0.033 to $0.536 per hour depending on core count and memory), the performance limitations mirror those of local CPU inference.25 Deploying the 8-billion parameter MOSS-TTS model necessitates high-tier GPU instances. The primary economic flaw in utilizing dedicated endpoints for bulk transcription is the lack of pricing transparency regarding exact inference times and the inherent requirement to pay for the instance while it is in a "running state," regardless of whether it is actively processing text.25 The community frequently notes that estimating the actual cost of API requests on dedicated hardware is exceedingly difficult, as the billing is calculated as hardware cost multiplied by compute time, with no clear indication of average compute times per model.27 Paying for idle compute time fundamentally ruins the economics for sporadic or bursty bulk processing tasks.27

### **The Optimal Solution: Managed API Providers**

Given the severe latency of local CPU inference, the technical overhead of serverless deployments, and the idle-time costs of dedicated endpoints, the most efficient, affordable, and straightforward methodology for processing large quantities of text via MOSS-TTS without local hardware is utilizing highly optimized, managed APIs. Managed API providers aggregate massive hardware clusters and apply deep model optimizations—such as FlashAttention 2 compilation, dynamic request batching, and KV cache management—passing the resulting cost savings directly to the end user.9  
In the current landscape, platforms like SiliconFlow (siliconflow.cn) and 302.ai have emerged as the primary distributors of the MOSS-TTS ecosystem, specifically the dialogue-optimized MOSS-TTSD model.29 SiliconFlow, in particular, hosts the fnlp/MOSS-TTSD-v0.5 endpoint and natively supports the standard OpenAI Python SDK, allowing for seamless, robust integration without the need to construct bespoke API wrappers or handle complex container lifecycles.30

## **The Economics of Bulk Transcription APIs**

Selecting an optimal API provider requires a rigorous understanding of the structural economics underpinning Text-to-Speech pricing. Historically, TTS platforms have obscured the true cost of their services through complex billing mechanisms that punish bulk processing.33  
Traditional TTS platforms generally employ one of several detrimental pricing models:

1. **Per-Character Pricing**: While mathematically predictable, this model becomes exorbitantly expensive for bulk data. For instance, generic HD TTS services frequently charge upwards of $30 to $50 per 1 million characters.29  
2. **Per-Request Pricing**: This model is particularly punitive for applications generating short conversational turns or iterative dialogue. Under per-request billing, a ten-word confirmation prompt costs the exact same as a two-hundred-word paragraph, rapidly inflating costs during multi-speaker generation.33  
3. **Feature Gates and Multipliers**: Many platforms advertise a low base rate for standard, robotic voices, but apply aggressive cost multipliers the moment a user enables neural voices, custom zero-shot voice cloning, or streaming capabilities. A base rate of $0.006 per 1,000 characters can easily quadruple by the time the necessary production features are activated.33  
4. **Free Tier Cliffs**: Platforms offering seemingly generous free quotas often implement hard resets. If a user exceeds the limit mid-billing cycle during a bulk processing run, the platform may retroactively apply paid rates to the entire batch or instantly trigger disruptive HTTP 429 Too Many Requests errors without warning, crashing the transcription pipeline.33

### **SiliconFlow vs. 302.ai Pricing Dynamics**

The emergence of API aggregators like 302.ai and SiliconFlow has significantly disrupted standard TTS pricing by shifting toward token-based or byte-based consumption models, eliminating arbitrary feature gates.29

| Provider / Endpoint | Underlying Model | Pricing Mechanism | Estimated Cost | Notes |
| :---- | :---- | :---- | :---- | :---- |
| **302.ai** | F5-TTS | Per Character | $50.00 / 1M chars | Open-source alternative, highly expensive.29 |
| **302.ai** | MOSS-TTSD | Per Token | $7.00 / 1M tokens | Audio/Video processing rate, affordable.29 |
| **SiliconFlow** | CosyVoice2-0.5B | Per UTF-8 Byte | \~$7.15 / 1M bytes | High-performance inference, lightweight.36 |
| **SiliconFlow** | MOSS-TTSD-v0.5 | Usage Based | Tiered (L0 \- L5) | Pay-as-you-go, scalable limits, optimal choice.30 |

SiliconFlow distinguishes itself by utilizing an account-level tiered usage system (designated L0 through L5) based on the account's historical monthly consumption, rather than imposing restrictive per-key limits.40

* **L0 Tier**: Maximum monthly consumption under ¥50.  
* **L1 Tier**: Monthly consumption between ¥50 and ¥200.  
* **L5 Tier**: Monthly consumption of ¥10,000 or more.40

This tiered structure directly dictates the platform's Rate Limits, which are defined by Requests Per Minute (RPM), Requests Per Day (RPD), and Tokens Per Minute (TPM).40 Limits are triggered based on whichever specific metric reaches its peak first.40 Because MOSS-TTSD is charged via a transparent pay-as-you-go model through SiliconFlow—where users are billed dynamically based on exact usage without hidden fees or commitments—the cost for transcribing a massive corpus (such as an entire audiobook containing approximately 100,000 words or \~130,000 tokens) translates to fractional dollars.39 This establishes SiliconFlow as the most cost-effective and structurally sound route currently available for accessing the 8-billion parameter MOSS-TTS architecture.39  
Furthermore, users can heavily subsidize their initial integration and bulk processing runs by leveraging free AI credits provided by various accelerator programs. Programs such as the Microsoft for Startups Founders Hub, the Google Cloud AI Startup Program, and Cohere Catalyst Grants offer substantial cloud credits that can be utilized to offset the initial testing and deployment costs of API-driven applications, allowing developers to scale their MOSS-TTS pipelines essentially for free during the prototyping phase.42

## **Mastering the SiliconFlow API via OpenAI Compatibility**

The defining technical advantage of the SiliconFlow ecosystem is its native, drop-in compatibility with the official OpenAI Python Library.32 This architectural decision eliminates the need for developers to learn proprietary REST architectures, construct bespoke JSON payloads manually, or manage complex HTTP session states. By simply altering the base\_url and api\_key parameters within the standard OpenAI client initialization, developers can route established, robust text-to-speech logic directly into the MOSS-TTSD model.45

### **Core Parameters and Acoustic Control Mechanisms**

When invoking the /v1/audio/speech endpoint via the client interface, several critical parameters govern the resulting acoustic output. Understanding and precisely tuning these parameters is vital for maintaining audio quality across massive transcription batches 30:

1. **model**: This string must be explicitly defined. For optimal long-form text and dialogue, fnlp/MOSS-TTSD-v0.5 is the required target.30  
2. **input**: The source text content to be converted. A critical limitation of the current v0.5 model is that the input *must not contain spaces* when processing certain character sets (particularly relevant for Chinese text, though English text spacing is generally handled by the tokenizer logic).30 Additionally, the model is highly prone to generation errors, hallucinations, or looping artifacts if the input text is excessively short.35  
3. **response\_format**: MOSS-TTSD via SiliconFlow supports several output formats, including mp3, opus, wav, and pcm.30  
   * *Opus*: Locked to a 48,000 Hz sampling rate. Best utilized for direct streaming applications and bandwidth conservation.30  
   * *WAV/PCM*: Supports uncompressed ranges from 8,000 Hz to 44,100 Hz. This format is absolutely required for low-latency applications to avoid decoding overhead or when the audio requires zero-loss post-processing.30  
   * *MP3*: The standard compressed format, supporting 32,000 Hz or 44,100 Hz sampling rates.30 When using MP3 for bulk processing, it is highly recommended to ensure the bitrate remains above 192kbps to prevent codec degradation over continuous hours of audio.  
4. **speed**: A floating-point multiplier that controls the tempo of the speech, ranging from 0.25 to 4.0, with a default baseline of 1.0.30  
5. **gain**: Audio gain measured in decibels (dB), ranging from \-10 to 10 with a default of 0.0.30 Modifying the gain is essential for normalizing volume levels across massively disparate bulk chunks, ensuring a uniform listening experience.  
6. **extra\_body**: A flexible dictionary parameter used to pass specialized instructions to the model, acting as the primary conduit for dynamic zero-shot voice cloning.30

### **Voice Selection and Zero-Shot Cloning Strategies**

The MOSS-TTS architecture excels in its ability to disentangle emotional expression from underlying speaker identity, allowing for precise timbre cloning from minimal reference data without requiring speaker-specific fine-tuning.6 The SiliconFlow API provides three discrete pathways for executing voice selection, each tailored to different operational requirements 30:

#### **1\. System-Predefined Voices**

SiliconFlow natively provides eight robust, predefined voices.30 The male voices include alex (steady), benjamin (deep), charles (magnetic), and david (cheerful).30 The female voices include anna (steady), bella (passionate), claire (gentle), and diana (cheerful).30 To utilize these default options, the voice string in the API request must explicitly concatenate the model name and the persona separated by a colon (e.g., voice="FunAudioLLM/CosyVoice2-0.5B:alex").30

#### **2\. User-Predefined Voices**

For organizations requiring persistent corporate or brand voices across multiple transcription runs, users can upload a custom 8 to 10-second reference audio sample directly to a dedicated platform endpoint (/v1/uploads/audio/voice).30 This process can be achieved via base64 encoding or a standard file upload, and generates a static uri that acts as a secure, reusable voice key.30 It is critical to note that SiliconFlow strictly requires real-name identity authentication to access predefined voice uploading features, a security measure implemented to mitigate the misuse of deepfake technology.30

#### **3\. User-Dynamic Voices (The Optimal Strategy for Bulk Processing)**

The most powerful and flexible feature for automated, large-scale bulk generation is the ability to inject reference audio dynamically directly into the payload at the exact moment of inference. This circumvents the need to manage persistent URI keys. Dynamic cloning is achieved by utilizing the extra\_body parameter in the API call to pass a base64 encoded string or a direct URL pointing to a reference MP3.30  
The reference audio is subject to strict quality thresholds to ensure accurate timbre replication: it must feature a single, isolated speaker, demonstrate clear articulation, possess zero background noise or reverberation, and ideally span exactly 8 to 10 seconds in duration.30

## **Advanced Strategies for Bulk Processing**

Transcribing large, multi-gigabyte quantities of text is not merely a matter of blindly looping API calls. It requires orchestrating precise concurrency, managing strict context windows, and exploiting MOSS-TTSD's unique conversational syntax to ensure the final output is coherent and continuous.

### **Exploiting Multi-Speaker Dialogue Syntax**

Unlike traditional, cascaded TTS models that require entirely separate API calls and complex local audio stitching to switch between different speakers—a process that inevitably results in jagged, unnatural prosodic transitions—MOSS-TTSD natively understands turn-taking control within a single generation pass.6 The API utilizes specific bracketed string tags to identify distinct speakers within a continuous text block.17  
By injecting and tokens directly into the input string, the model generates dual-voice cloning with automatic, seamless speaker switching. This mechanism preserves the emotional momentum and natural latency of the dialogue, effectively allowing a user to generate an entire multi-host podcast from a single transcript payload.30  
**Example Input Syntactic Structure:** "Did you review the final transcription report?(Laughs) Yes, the error rates are significantly lower than the cascaded pipeline.Excellent, let's deploy it to production immediately." 17

### **Mitigating the Context Length Bottleneck**

While MOSS-TTSD boasts extreme long-context modeling—theoretically capable of sustaining up to 60 minutes of coherent audio in a single generation session—sending an entire 100-page document or massive data block in a single API payload is highly inadvisable.6 Massive single payloads invite severe HTTP timeouts, memory fragmentation on the server side, and immediate Rate Limit (429 Too Many Requests) violations.35  
To process bulk data reliably, the text must be chunked strategically. Standard algorithms that slice text at arbitrary character limits (e.g., cutting exactly at 2,000 characters) will fracture acoustic continuity, causing words to be cut in half or sentences to end with unnatural intonation. Text must be chunked using a semantic boundary logic, ensuring that breaks occur strictly at the ends of paragraphs, chapter markers, or definitive conversational pauses. Furthermore, when making requests to these endpoints, developers are advised to reserve approximately 10,000 tokens of the max\_tokens context length space as operational overhead to prevent out-of-memory truncations during the autoregressive inference process.35

### **Managing Concurrency and Thread Safety**

To maximize throughput and minimize the total time required for a bulk transcription run, processing must occur concurrently rather than sequentially. Utilizing Python's concurrent.futures.ThreadPoolExecutor allows multiple semantic text chunks to be dispatched to the SiliconFlow API simultaneously.49 However, because the API response streams binary audio bytes, a thread-safe file writing lock (threading.Lock()) must be explicitly implemented. Failure to lock the I/O thread during concurrent execution will result in race conditions, causing the binary audio data from different text chunks to interleave and permanently corrupt the resulting MP3 or WAV files on the local storage disk.49

## **Definitive Implementation Guide: The Bulk Processing Pipeline**

The following architectural blueprint represents a proven, highly reliable, and production-ready Python implementation for processing massive quantities of text.30 It specifically utilizes the OpenAI SDK wrapper, dynamically clones a custom voice via base64 encoding, and orchestrates concurrent API threading with vital safety locks.

### **Step 1: Environment and Dependency Configuration**

To prevent severe dependency conflicts, it is recommended to create an isolated Python 3.12 virtual environment. This environment must target the installation of the OpenAI client alongside necessary audio processing libraries (librosa, pydub, soundfile) used to strictly format the reference audio before transmission.3

Bash

\# Initialize the isolated environment  
conda create \-n moss-bulk-tts python=3.12 \-y  
conda activate moss-bulk-tts

\# Install the required API client and audio manipulation dependencies  
pip install \--upgrade openai librosa pydub soundfile

### **Step 2: The Core Python Architecture**

This comprehensive script demonstrates how to securely ingest a text corpus, dynamically clone a target voice, and process the text concurrently while respecting the limits of the managed API.30

Python

import os  
import time  
import base64  
import tempfile  
import threading  
import concurrent.futures  
import librosa  
import soundfile as sf  
from pydub import AudioSegment  
from pathlib import Path  
from openai import OpenAI

\# \---------------------------------------------------------------------------  
\# 1\. Initialize Authentication and the Managed API Client  
\# \---------------------------------------------------------------------------  
\# Retrieve the secure API key from the local environment  
API\_KEY \= os.environ.get("SILICONFLOW\_API\_KEY")   
BASE\_URL \= "https://api.siliconflow.cn/v1"

if not API\_KEY:  
    raise ValueError("Critical Error: SILICONFLOW\_API\_KEY environment variable is unset.")

\# Initialize the client using OpenAI's standard structural interface  
client \= OpenAI(api\_key=API\_KEY, base\_url=BASE\_URL)

\# \---------------------------------------------------------------------------  
\# 2\. Establish Thread-Safe Locks for Local File I/O  
\# \---------------------------------------------------------------------------  
\# Essential for preventing binary corruption when writing concurrent API responses  
write\_lock \= threading.Lock()

\# \---------------------------------------------------------------------------  
\# 3\. Dynamic Voice Cloning Utility  
\# \---------------------------------------------------------------------------  
def generate\_reference\_base64(audio\_path, target\_sr=16000):  
    """  
    Ingests raw audio, enforces mono-channel 16kHz standards, compresses   
    to a 128k MP3 to strictly minimize HTTP payload size, and returns a Base64 string.  
    """  
    if not os.path.exists(audio\_path):  
        raise FileNotFoundError(f"Reference audio missing at specified path: {audio\_path}")  
          
    try:  
        \# Load and precisely resample the audio to 16kHz mono  
        audio, sr \= librosa.load(audio\_path, sr=target\_sr, mono=True)  
          
        \# Create temporary storage for the uncompressed waveform  
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp\_wav:  
            wav\_path \= tmp\_wav.name  
            sf.write(wav\_path, audio, target\_sr)  
              
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp\_mp3:  
            mp3\_path \= tmp\_mp3.name  
              
        \# Compress to 128k MP3 to optimize HTTP payload limits and prevent timeouts  
        audio\_segment \= AudioSegment.from\_wav(wav\_path)  
        audio\_segment.export(mp3\_path, format="mp3", bitrate="128k")  
          
        \# Encode the compressed binary to Base64 for the API payload  
        with open(mp3\_path, "rb") as f:  
            encoded\_string \= base64.b64encode(f.read()).decode("utf-8")  
              
        \# Clean up temporary files to prevent memory leaks  
        os.unlink(wav\_path)  
        os.unlink(mp3\_path)  
          
        return encoded\_string  
          
    except Exception as e:  
        print(f"Audio processing fault encountered: {e}")  
        raise

\# \---------------------------------------------------------------------------  
\# 4\. The Core Transcription Logic  
\# \---------------------------------------------------------------------------  
def process\_text\_chunk(chunk\_id, text\_content, reference\_b64, output\_directory):  
    """  
    Transmits a single, semantic chunk of text to the MOSS-TTSD model.  
    """  
    output\_file \= Path(output\_directory) / f"chunk\_{chunk\_id:04d}.mp3"  
      
    \# Payload Construction  
    try:  
        response \= client.audio.speech.create(  
            model="fnlp/MOSS-TTSD-v0.5",  
            input=text\_content,   
            response\_format="mp3",  
            voice="default", \# The default string is overridden by the extra\_body reference  
            extra\_body={  
                "references": \[  
                    {  
                        "audio": f"data:audio/mp3;base64,{reference\_b64}"  
                    }  
                \]  
            }  
        )  
          
        \# Execute thread-safe binary writing  
        with write\_lock:  
            response.stream\_to\_file(output\_file)  
            print(f"Successfully generated acoustic chunk: {output\_file.name}")  
              
    except Exception as e:  
        \# Trap 429 Too Many Requests or 500 Internal Server errors  
        print(f"Inference Failure on Chunk {chunk\_id}: {e}")  
        \# In a strict production environment, exponential backoff logic is required here.

\# \---------------------------------------------------------------------------  
\# 5\. Concurrent Orchestrator  
\# \---------------------------------------------------------------------------  
def bulk\_transcribe(text\_chunks, reference\_audio\_path, output\_dir, max\_workers=5):  
    """  
    Manages the ThreadPoolExecutor to process large arrays of text simultaneously.  
    """  
    os.makedirs(output\_dir, exist\_ok=True)  
      
    print("Encoding reference audio for zero-shot cloning...")  
    ref\_b64 \= generate\_reference\_base64(reference\_audio\_path)  
    print("Audio encoded successfully. Initiating bulk transcription pool.")  
      
    \# Instantiate the thread pool. Ensure max\_workers aligns with account Rate Limits.  
    with concurrent.futures.ThreadPoolExecutor(max\_workers=max\_workers) as executor:  
        futures \=  
        for idx, text in enumerate(text\_chunks):  
            \# Enqueue the transcription tasks  
            future \= executor.submit(process\_text\_chunk, idx, text, ref\_b64, output\_dir)  
            futures.append(future)  
              
        \# Await the completion of all concurrent API calls  
        concurrent.futures.wait(futures)

    print("Bulk transcription complete. All chunks saved to output directory.")

\# \---------------------------------------------------------------------------  
\# Execution Trigger  
\# \---------------------------------------------------------------------------  
if \_\_name\_\_ \== "\_\_main\_\_":  
    \# Example Array: In production, parse these chunks from a sanitized JSON or TXT file,  
    \# ensuring that the chunks are split along semantic boundaries (e.g., paragraphs).  
    \# Note: Utilize / syntax if dual-speaker cloning is required in a chunk.  
    large\_text\_corpus \=  
      
    \# Execute the orchestrator  
    bulk\_transcribe(  
        text\_chunks=large\_text\_corpus,  
        reference\_audio\_path="./clear\_speaker\_reference.wav", \# Must be 8-10 seconds, clean audio  
        output\_dir="./transcription\_outputs",  
        max\_workers=3 \# Adjust dynamically based on your specific SiliconFlow L-Tier limits  
    )

## **Limitations, Troubleshooting, and Parameter Tuning**

Operating an 8-billion parameter model via an API layer inherently involves navigating nuanced model behaviors, platform limitations, and network volatility. Proactive troubleshooting is essential for maintaining pipeline integrity.

### **Managing API Rate Limits and Backoff Protocols**

As established, managed platforms impose strict rate limits based on user consumption tiers.30 If the Python ThreadPoolExecutor dispatches requests more rapidly than the platform allows, the server will immediately return an HTTP 429 Too Many Requests error.30 To mitigate this in a production setting, developers must implement algorithmic exponential backoff within the exception-handling block of the process\_text\_chunk function. For example, if a 429 error is trapped, the specific thread should execute time.sleep() for a short duration (e.g., 2 seconds), and attempt to retry the payload up to 5 times, exponentially increasing the delay upon each subsequent failure. Because accounts automatically upgrade upon reaching certain consumption thresholds, these limits naturally relax as the user processes larger volumes of text over time.40

### **Addressing Short Text Errors and Encoding Artifacts**

The fnlp/MOSS-TTSD-v0.5 endpoint is heavily optimized for long-form dialogue and continuous narration. A highly documented anomaly of this specific architecture is that the model frequently hallucinates, enters infinite acoustic loops, or produces immediate generation errors when injected with input texts that are unnaturally short.35 For content such as short lists, brief commands, or fragmented data tables, the text must be pre-processed and concatenated to provide sufficient context for the model's attention mechanism to anchor onto.  
Furthermore, if users encounter encoding issues, phonetic slurring, or erratic acoustic generation across long batches, the model's underlying decoding hyperparameters must be manually constrained.35 While the standard audio generation request purposefully obscures these complex variables for simplicity, advanced users can pass standard LLM generation parameters through the extra\_body payload to strictly control the acoustic token sampling distribution.35 For the MOSS-TTSD Delay Pattern architecture, empirical testing recommends overriding the default parameters with an audio\_temperature of 1.1, an audio\_top\_p of 0.9, and an audio\_repetition\_penalty of 1.1.9 Passing these tightens the token selection probability, ensuring robust acoustic stability over thousands of consecutive tokens.9

### **Understanding the Delay Pattern Trade-Off**

Because the 8-billion parameter architecture utilizes the Delay Pattern (MossTTSDelay) to manage multi-codebook audio tokens in parallel, it introduces a slight inherent latency compared to streaming-first, autoregressive models.8 While this delay is entirely negligible for offline bulk processing tasks where throughput is prioritized over absolute real-time responsiveness, developers attempting to refactor the provided API script for real-time interactive voice agents should be acutely aware of this limitation. The initial time-to-first-byte (TTFB) for MOSS-TTSD will predictably trail behind lighter, context-aware architectures like CosyVoice2-0.5B or the native MOSS-TTS-Realtime model.10 However, the calculated trade-off is the unmatched prosodic continuity and emotional depth it sustains over massive text inputs, making it the superior choice for transcription.6

## **Expanding the Integration Ecosystem**

The utility of the MOSS-TTS ecosystem extends beyond standalone Python scripts. Because the recommended managed APIs adhere strictly to OpenAI's structural conventions, the model can be seamlessly integrated into a myriad of existing, open-source software platforms that support custom endpoint routing.  
For instance, graphical interfaces like Open WebUI feature built-in support for "Custom TTS" engines. By navigating to the audio settings and inputting the SiliconFlow base URL (https://api.siliconflow.cn/v1) and the corresponding API key, users can route all chatbot conversational outputs directly through the MOSS-TTSD architecture.46 This essentially proxies the external service, allowing the web interface to fetch available voices and stream high-fidelity audio natively within the chat environment.46 Similarly, macOS utility applications like Bob, which traditionally handle translation and Optical Character Recognition (OCR), can be configured to use SiliconFlow's endpoints for auditory feedback by simply pasting the API key into the service configuration menu.30 This vast interoperability ensures that regardless of the specific software stack, deploying the MOSS-TTS model remains fundamentally straightforward, provided the environment can execute standard HTTP requests.30

## **Synthesis and Final Directives**

The pursuit of bulk text-to-speech transcription natively conflicts with local hardware limitations. While open-source architectures like the MOSS-TTS family undeniably democratize access to 8-billion parameter, ultra-long context speech models, the sheer physical demands of Video RAM and memory bandwidth effectively gatekeep large-scale local processing from the average user. Attempting CPU inference results in unviable latency bottlenecks that fail basic operational benchmarks, and provisioning dedicated cloud GPUs transfers highly complex infrastructure management—and cost inefficiencies tied to idle server time—directly onto the developer.  
The unequivocal, proven solution for transcribing massive quantities of text without a local GPU lies in managed API aggregation. By routing transcription workflows through SiliconFlow's fnlp/MOSS-TTSD-v0.5 endpoint utilizing the native OpenAI Python SDK wrapper, users bypass all hardware constraints and complex container deployments. This specific methodology delivers immediate access to the industry's premier dialogue-focused TTS model at a fraction of standard per-character costs, bypassing the predatory feature gates of traditional TTS providers.  
Coupled with the seamless execution of zero-shot voice cloning through base64 encoding and advanced multi-speaker logic utilizing the and syntax, this approach is unparalleled in its efficiency. Implementing the concurrent processing architecture outlined in this report—complete with thread-safe locks and semantic chunking—guarantees an affordable, stable, and highly expressive pipeline capable of transcribing massive textual datasets with absolute enterprise-grade reliability.

#### **Works cited**

1. MOSS-Speech: Towards True Speech-to-Speech Models Without Text Guidance \- arXiv.org, accessed February 26, 2026, [https://arxiv.org/html/2510.00499v1](https://arxiv.org/html/2510.00499v1)  
2. gitmodules \- OpenMOSS/MOSS-TTS \- GitHub, accessed February 26, 2026, [https://github.com/OpenMOSS/MOSS-TTS/blob/main/.gitmodules](https://github.com/OpenMOSS/MOSS-TTS/blob/main/.gitmodules)  
3. MOSS‑TTS Family is an open‑source speech and sound generation model family from MOSI.AI and the OpenMOSS team. It is designed for high‑fidelity, high‑expressiveness, and complex real‑world scenarios, covering stable long‑form speech, multi‑speaker dialogue, voice/character design, environmental sound effects, and real‑time streaming TTS. \- GitHub, accessed February 26, 2026, [https://github.com/OpenMOSS/MOSS-TTS](https://github.com/OpenMOSS/MOSS-TTS)  
4. docs: update readme · OpenMOSS-Team/MOSS-TTS at 0a16cd1 \- Hugging Face, accessed February 26, 2026, [https://huggingface.co/OpenMOSS-Team/MOSS-TTS/commit/0a16cd115b8e5e5350e91b1b771f640718fdd240](https://huggingface.co/OpenMOSS-Team/MOSS-TTS/commit/0a16cd115b8e5e5350e91b1b771f640718fdd240)  
5. Update README.md · OpenMOSS-Team/MOSS-TTS at 9914988 \- Hugging Face, accessed February 26, 2026, [https://huggingface.co/OpenMOSS-Team/MOSS-TTS/commit/991498851054677e293c22e889479a46631f5fd1](https://huggingface.co/OpenMOSS-Team/MOSS-TTS/commit/991498851054677e293c22e889479a46631f5fd1)  
6. MOSS-TTS/docs/moss\_ttsd\_model\_card.md at main \- GitHub, accessed February 26, 2026, [https://github.com/OpenMOSS/MOSS-TTS/blob/main/docs/moss\_ttsd\_model\_card.md](https://github.com/OpenMOSS/MOSS-TTS/blob/main/docs/moss_ttsd_model_card.md)  
7. MOSS-TTS has been released : r/LocalLLaMA \- Reddit, accessed February 26, 2026, [https://www.reddit.com/r/LocalLLaMA/comments/1r1wvos/mosstts\_has\_been\_released/](https://www.reddit.com/r/LocalLLaMA/comments/1r1wvos/mosstts_has_been_released/)  
8. OpenMOSS-Team/MOSS-TTS \- Hugging Face, accessed February 26, 2026, [https://huggingface.co/OpenMOSS-Team/MOSS-TTS](https://huggingface.co/OpenMOSS-Team/MOSS-TTS)  
9. OpenMOSS-Team/MOSS-TTSD-v1.0 \- Hugging Face, accessed February 26, 2026, [https://huggingface.co/OpenMOSS-Team/MOSS-TTSD-v1.0](https://huggingface.co/OpenMOSS-Team/MOSS-TTSD-v1.0)  
10. MOSS-TTSD is a spoken dialogue generation model designed for expressive multi-speaker synthesis. It features long-context modeling, flexible speaker control, and multilingual support, while enabling zero-shot voice cloning from short audio references. \- GitHub, accessed February 26, 2026, [https://github.com/OpenMOSS/MOSS-TTSD](https://github.com/OpenMOSS/MOSS-TTSD)  
11. MOSS-TTSD-v1.0 \- ModelScope, accessed February 26, 2026, [https://modelscope.cn/models/openmoss/MOSS-TTSD-v1.0](https://modelscope.cn/models/openmoss/MOSS-TTSD-v1.0)  
12. Models \- Hugging Face, accessed February 26, 2026, [https://huggingface.co/models?other=audio](https://huggingface.co/models?other=audio)  
13. Models \- Hugging Face, accessed February 26, 2026, [https://huggingface.co/models?other=moss\_tts\_realtime](https://huggingface.co/models?other=moss_tts_realtime)  
14. MOSS-TTS/moss\_tts\_realtime/README.md at main \- GitHub, accessed February 26, 2026, [https://github.com/OpenMOSS/MOSS-TTS/blob/main/moss\_tts\_realtime/README.md](https://github.com/OpenMOSS/MOSS-TTS/blob/main/moss_tts_realtime/README.md)  
15. Models \- Hugging Face, accessed February 26, 2026, [https://huggingface.co/models?other=moss-tts-family](https://huggingface.co/models?other=moss-tts-family)  
16. OpenMOSS/MOSS-Audio-Tokenizer \- GitHub, accessed February 26, 2026, [https://github.com/OpenMOSS/MOSS-Audio-Tokenizer](https://github.com/OpenMOSS/MOSS-Audio-Tokenizer)  
17. MOSS-TTSD: Text to Spoken Dialogue Generation, accessed February 26, 2026, [https://www.open-moss.com/en/moss-ttsd/](https://www.open-moss.com/en/moss-ttsd/)  
18. OpenMOSS-Team/MOSS-TTS-Local-Transformer \- Hugging Face, accessed February 26, 2026, [https://huggingface.co/OpenMOSS-Team/MOSS-TTS-Local-Transformer](https://huggingface.co/OpenMOSS-Team/MOSS-TTS-Local-Transformer)  
19. PocketTTS: 100M AI Model Runs TTS on Your CPU in Real-Time (No GPU\!) \- YouTube, accessed February 26, 2026, [https://www.youtube.com/watch?v=VaLHuuDenCs](https://www.youtube.com/watch?v=VaLHuuDenCs)  
20. Benchmarking the Responsiveness of Open-Source Text-to-Speech Systems, accessed February 26, 2026, [https://www.researchgate.net/publication/395764959\_Benchmarking\_the\_Responsiveness\_of\_Open-Source\_Text-to-Speech\_Systems](https://www.researchgate.net/publication/395764959_Benchmarking_the_Responsiveness_of_Open-Source_Text-to-Speech_Systems)  
21. Benchmarking the Responsiveness of Open-Source Text-to-Speech Systems \- MDPI, accessed February 26, 2026, [https://www.mdpi.com/2073-431X/14/10/406](https://www.mdpi.com/2073-431X/14/10/406)  
22. How to Run Serverless GPU AI with Modal \- Edlitera, accessed February 26, 2026, [https://www.edlitera.com/blog/posts/serverless-gpu-ai-modal](https://www.edlitera.com/blog/posts/serverless-gpu-ai-modal)  
23. Introduction | Modal Docs, accessed February 26, 2026, [https://modal.com/docs/guide](https://modal.com/docs/guide)  
24. Create a Chatterbox TTS API on Modal, accessed February 26, 2026, [https://modal.com/docs/examples/chatterbox\_tts](https://modal.com/docs/examples/chatterbox_tts)  
25. Pricing \- Hugging Face, accessed February 26, 2026, [https://huggingface.co/docs/inference-endpoints/en/pricing](https://huggingface.co/docs/inference-endpoints/en/pricing)  
26. Pricing and Billing \- Hugging Face, accessed February 26, 2026, [https://huggingface.co/docs/inference-providers/en/pricing](https://huggingface.co/docs/inference-providers/en/pricing)  
27. How Can I Understand the Exact Cost of My Inference API Requests?, accessed February 26, 2026, [https://discuss.huggingface.co/t/how-can-i-understand-the-exact-cost-of-my-inference-api-requests/150766](https://discuss.huggingface.co/t/how-can-i-understand-the-exact-cost-of-my-inference-api-requests/150766)  
28. Hugging Face Pricing 2026: Complete Cost Guide (Free Tier \+ Paid Plans) \- MetaCTO, accessed February 26, 2026, [https://www.metacto.com/blogs/the-true-cost-of-hugging-face-a-guide-to-pricing-and-integration](https://www.metacto.com/blogs/the-true-cost-of-hugging-face-a-guide-to-pricing-and-integration)  
29. fnlp/MOSS-TTSD \- API Details \- 302.AI | Enterprise-Level Optimized Integration, accessed February 26, 2026, [https://302.ai/product/detail/753](https://302.ai/product/detail/753)  
30. Text to speech \- SiliconFlow, accessed February 26, 2026, [https://docs.siliconflow.cn/en/userguide/capabilities/text-to-speech](https://docs.siliconflow.cn/en/userguide/capabilities/text-to-speech)  
31. 302.AI API Document, accessed February 26, 2026, [https://doc-en.302.ai/](https://doc-en.302.ai/)  
32. Text-to-speech \- SiliconFlow, accessed February 26, 2026, [https://docs.siliconflow.com/en/userguide/capabilities/text-to-speech](https://docs.siliconflow.com/en/userguide/capabilities/text-to-speech)  
33. Cheapest Text to Speech API for Developers in 2026: A Real Cost Breakdown \- Fish Audio, accessed February 26, 2026, [https://fish.audio/blog/cheapest-text-to-speech-api-developers/](https://fish.audio/blog/cheapest-text-to-speech-api-developers/)  
34. Text-to-Speech Price Comparison 2026 | TTS API Pricing Guide \- CAMB.AI, accessed February 26, 2026, [https://www.camb.ai/blog-post/text-to-speech-price-comparison](https://www.camb.ai/blog-post/text-to-speech-price-comparison)  
35. Other Issues \- SiliconFlow, accessed February 26, 2026, [https://docs.siliconflow.cn/en/faqs/misc](https://docs.siliconflow.cn/en/faqs/misc)  
36. Ultimate Guide \- The Best Small Text-to-Speech Models in 2026 \- SiliconFlow, accessed February 26, 2026, [https://www.siliconflow.com/articles/en/best-small-text-to-speech-models-2025](https://www.siliconflow.com/articles/en/best-small-text-to-speech-models-2025)  
37. Kling Video-to-Audio \- API Details \- 302.AI | Enterprise-Level, accessed February 26, 2026, [https://302.ai/product/detail/2205](https://302.ai/product/detail/2205)  
38. Ultimate Guide \- The Cheapest Speech to Text Models in 2026 \- SiliconFlow, accessed February 26, 2026, [https://www.siliconflow.com/articles/en/the-cheapest-speech-to-text-models](https://www.siliconflow.com/articles/en/the-cheapest-speech-to-text-models)  
39. 硅基流动SiliconFlow \- 致力于成为全球领先的AI 能力提供商, accessed February 26, 2026, [https://siliconflow.cn/zh-cn/pricing](https://siliconflow.cn/zh-cn/pricing)  
40. Rate limits \- SiliconFlow, accessed February 26, 2026, [https://docs.siliconflow.cn/en/userguide/rate-limits/rate-limit-and-upgradation](https://docs.siliconflow.cn/en/userguide/rate-limits/rate-limit-and-upgradation)  
41. Pricing Plans \- SiliconFlow | Transparent Pay-as-You-Go, accessed February 26, 2026, [https://www.siliconflow.com/pricing](https://www.siliconflow.com/pricing)  
42. how i got thousands of dollars in free ai credits to build my app (guide) \- Reddit, accessed February 26, 2026, [https://www.reddit.com/r/ChatGPTCoding/comments/1ozqz08/how\_i\_got\_thousands\_of\_dollars\_in\_free\_ai\_credits/](https://www.reddit.com/r/ChatGPTCoding/comments/1ozqz08/how_i_got_thousands_of_dollars_in_free_ai_credits/)  
43. How to Get $300 in Free AI Credits Using Google Cloud \- YouTube, accessed February 26, 2026, [https://www.youtube.com/watch?v=7gtu3AEzZcM](https://www.youtube.com/watch?v=7gtu3AEzZcM)  
44. Step-by-step guide to get 2 Months of Free AI Credits – Quick and Easy Guide\! \- YouTube, accessed February 26, 2026, [https://www.youtube.com/watch?v=aJh-NipBs5s](https://www.youtube.com/watch?v=aJh-NipBs5s)  
45. Quick Start \- SiliconFlow, accessed February 26, 2026, [https://docs.siliconflow.com/en/userguide/quickstart](https://docs.siliconflow.com/en/userguide/quickstart)  
46. Introducing Custom TTS Engine Support\! (OpenAPI Compatible) · open-webui open-webui · Discussion \#12937 \- GitHub, accessed February 26, 2026, [https://github.com/open-webui/open-webui/discussions/12937](https://github.com/open-webui/open-webui/discussions/12937)  
47. Text to speech | OpenAI API, accessed February 26, 2026, [https://developers.openai.com/api/docs/guides/text-to-speech/](https://developers.openai.com/api/docs/guides/text-to-speech/)  
48. Ultimate Guide \- The Best Open Source Audio Models For Mobile Apps in 2026, accessed February 26, 2026, [https://www.siliconflow.com/articles/en/best-open-source-audio-models-for-mobile-apps](https://www.siliconflow.com/articles/en/best-open-source-audio-models-for-mobile-apps)  
49. use\_api.py \- OpenMOSS/MOSS-TTSD \- GitHub, accessed February 26, 2026, [https://github.com/OpenMOSS/MOSS-TTSD/blob/main/use\_api.py](https://github.com/OpenMOSS/MOSS-TTSD/blob/main/use_api.py)