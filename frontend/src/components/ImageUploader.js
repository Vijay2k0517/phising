import { useState, useRef } from "react";
import { Upload, Image as ImageIcon, QrCode, X, Loader2 } from "lucide-react";
import { analyzeImage, analyzeQRCode } from "../services/api";
import { toast } from "sonner";

const ImageUploader = ({ onResult, mode = "image" }) => {
  const [selectedImage, setSelectedImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisMode, setAnalysisMode] = useState(mode); // "image" or "qr"
  const fileInputRef = useRef(null);

  const handleFileSelect = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.type.startsWith("image/")) {
      toast.error("Please select an image file");
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      toast.error("Image size must be less than 5MB");
      return;
    }

    setSelectedImage(file);
    
    // Create preview
    const reader = new FileReader();
    reader.onload = (event) => {
      setImagePreview(event.target.result);
    };
    reader.readAsDataURL(file);
  };

  const handleAnalyze = async () => {
    if (!selectedImage || !imagePreview) {
      toast.error("Please select an image first");
      return;
    }

    setIsAnalyzing(true);
    try {
      let result;
      if (analysisMode === "qr") {
        result = await analyzeQRCode(imagePreview);
        toast.success("QR code analysis completed");
      } else {
        result = await analyzeImage(imagePreview);
        toast.success("Image analysis completed");
      }

      if (onResult) {
        onResult(result);
      }
    } catch (error) {
      console.error("Analysis failed:", error);
      toast.error("Analysis failed. Please try again.");
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleClear = () => {
    setSelectedImage(null);
    setImagePreview(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  return (
    <div className="bg-card border rounded-lg p-6 mb-6">
      <div className="flex items-center gap-4 mb-4">
        <div className="flex gap-2">
          <button
            onClick={() => setAnalysisMode("image")}
            className={`px-4 py-2 rounded-lg transition-all ${
              analysisMode === "image"
                ? "bg-primary text-primary-foreground"
                : "bg-muted text-muted-foreground hover:bg-muted/80"
            }`}
          >
            <div className="flex items-center gap-2">
              <ImageIcon className="w-4 h-4" />
              <span>OCR Analysis</span>
            </div>
          </button>
          <button
            onClick={() => setAnalysisMode("qr")}
            className={`px-4 py-2 rounded-lg transition-all ${
              analysisMode === "qr"
                ? "bg-primary text-primary-foreground"
                : "bg-muted text-muted-foreground hover:bg-muted/80"
            }`}
          >
            <div className="flex items-center gap-2">
              <QrCode className="w-4 h-4" />
              <span>QR Scanner</span>
            </div>
          </button>
        </div>
      </div>

      {!imagePreview ? (
        <div
          onClick={() => fileInputRef.current?.click()}
          className="border-2 border-dashed border-border rounded-lg p-12 text-center cursor-pointer hover:border-primary transition-colors"
        >
          <Upload className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
          <p className="text-lg font-semibold mb-2">
            {analysisMode === "qr" ? "Upload QR Code Image" : "Upload Image for OCR Analysis"}
          </p>
          <p className="text-sm text-muted-foreground mb-4">
            Click to select or drag and drop
          </p>
          <p className="text-xs text-muted-foreground">
            Supports PNG, JPEG, GIF (Max 5MB)
          </p>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            onChange={handleFileSelect}
            className="hidden"
          />
        </div>
      ) : (
        <div className="space-y-4">
          <div className="relative">
            <img
              src={imagePreview}
              alt="Preview"
              className="w-full max-h-64 object-contain rounded-lg border"
            />
            <button
              onClick={handleClear}
              className="absolute top-2 right-2 p-2 bg-destructive text-destructive-foreground rounded-full hover:bg-destructive/90"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="flex gap-4">
            <button
              onClick={() => fileInputRef.current?.click()}
              className="flex-1 px-4 py-2 border rounded-lg hover:bg-muted transition-colors"
            >
              Change Image
            </button>
            <button
              onClick={handleAnalyze}
              disabled={isAnalyzing}
              className="flex-1 px-6 py-2 bg-primary text-primary-foreground rounded-lg hover:scale-105 transition-all disabled:opacity-50 flex items-center justify-center gap-2"
            >
              {isAnalyzing ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Analyzing...</span>
                </>
              ) : (
                <>
                  {analysisMode === "qr" ? (
                    <>
                      <QrCode className="w-4 h-4" />
                      <span>Scan QR Code</span>
                    </>
                  ) : (
                    <>
                      <ImageIcon className="w-4 h-4" />
                      <span>Analyze Image</span>
                    </>
                  )}
                </>
              )}
            </button>
          </div>

          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            onChange={handleFileSelect}
            className="hidden"
          />
        </div>
      )}
    </div>
  );
};

export default ImageUploader;
