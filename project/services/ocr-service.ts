export interface ScanResult {
    rawText: string[];
    structured: Record<string, string | number | { value: number; unit: string; reference_range: string }>;
    confidence: number;
    aiAnalysis?: {
        risk: string;
        level: string;
        action: string;
    };
}

/**
 * Simulates sending an image to a self-hosted PaddleOCR server.
 * In production, replace `MOCK_DELAY` with a real fetch call.
 */
/**
 * Sends an image to the FastAPI backend for real OCR and DeepSeek analysis.
 */
export async function scanDocumentWithPaddle(imageUri: string): Promise<ScanResult> {
    console.log(`[AI Assistant] Scanning image: ${imageUri}`);

    const formData = new FormData();
    // In React Native, we need to handle the URI properly for FormData
    const filename = imageUri.split('/').pop();
    const match = /\.(\w+)$/.exec(filename || '');
    const type = match ? `image/${match[1]}` : `image`;

    if (imageUri.startsWith('blob:')) {
        const response = await fetch(imageUri);
        const blob = await response.blob();
        formData.append('file', blob, filename);
    } else {
        formData.append('file', {
            uri: imageUri,
            name: filename,
            type: type,
        } as any);
    }

    try {
        const response = await fetch('http://127.0.0.1:8000/ocr/scan', {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            const message = errorData.detail || errorData.message || `Server Error ${response.status}`;
            throw new Error(message);
        }

        const data = await response.json();
        return {
            rawText: data.rawText || [],
            structured: data.structured || {},
            confidence: parseFloat(data.confidence) / 100 || 0.9,
            // Pass through the analysis results for the UI to use
            aiAnalysis: {
                risk: data.risk,
                level: data.level,
                action: data.action
            }
        };
    } catch (error) {
        console.error("OCR Service Error:", error);
        throw error;
    }
}
