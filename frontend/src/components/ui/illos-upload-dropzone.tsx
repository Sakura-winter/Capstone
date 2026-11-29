"use client";

import React, { useState, useRef, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils";
import { 
  FileText, 
  CheckCircle2, 
  X, 
  Upload, 
  Sparkles,
  ArrowUp,
  FileCheck
} from "lucide-react";

export interface IllosUploadDropzoneProps {
  className?: string;
  accept?: string;
  maxSizeMB?: number;
  onFileSelect?: (file: File) => void;
  onFileRemove?: () => void;
  isAnalyzing?: boolean;
}

export function IllosUploadDropzone({
  className,
  accept = ".pdf,.docx,.txt,image/*",
  maxSizeMB = 10,
  onFileSelect,
  onFileRemove,
  isAnalyzing = false,
}: IllosUploadDropzoneProps) {
  const [isDragOver, setIsDragOver] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [isSimulatingUpload, setIsSimulatingUpload] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(false);
  }, []);

  const processFile = useCallback(
    (file: File) => {
      setSelectedFile(file);
      setIsSimulatingUpload(true);
      setUploadProgress(0);

      // Smooth upload progress bar animation
      let progress = 0;
      const interval = setInterval(() => {
        progress += Math.floor(Math.random() * 20) + 15;
        if (progress >= 100) {
          progress = 100;
          clearInterval(interval);
          setUploadProgress(100);
          setTimeout(() => {
            setIsSimulatingUpload(false);
            if (onFileSelect) onFileSelect(file);
          }, 350);
        } else {
          setUploadProgress(progress);
        }
      }, 90);
    },
    [onFileSelect]
  );

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setIsDragOver(false);
      const files = e.dataTransfer.files;
      if (files && files.length > 0) {
        processFile(files[0]);
      }
    },
    [processFile]
  );

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      processFile(files[0]);
    }
  };

  const handleRemove = (e: React.MouseEvent) => {
    e.stopPropagation();
    setSelectedFile(null);
    setUploadProgress(0);
    setIsSimulatingUpload(false);
    if (fileInputRef.current) fileInputRef.current.value = "";
    if (onFileRemove) onFileRemove();
  };

  return (
    <div
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={() => fileInputRef.current?.click()}
      className={cn(
        "relative w-full rounded-[32px] border-2 border-dashed p-8 sm:p-10 text-center transition-all duration-300 cursor-pointer overflow-hidden group select-none",
        isDragOver
          ? "border-[#C15F3C] bg-[#C15F3C]/5 scale-[1.01] shadow-xl shadow-[#C15F3C]/10"
          : "border-[#D7D0C4] dark:border-white/15 bg-white/70 dark:bg-[#161B24]/80 hover:border-[#C15F3C]/60 hover:bg-[#F9F6F0] dark:hover:bg-[#1C222E]",
        className
      )}
    >
      <input
        ref={fileInputRef}
        type="file"
        accept={accept}
        onChange={handleFileInputChange}
        className="hidden"
      />

      {/* Decorative ambient background blur */}
      <div 
        className={cn(
          "absolute inset-0 pointer-events-none transition-opacity duration-500 -z-10",
          isDragOver ? "opacity-100" : "opacity-0"
        )}
        style={{
          background: "radial-gradient(ellipse at center, rgba(193, 95, 60, 0.12) 0%, transparent 70%)"
        }}
      />

      {/* ── Animated Isometric Illos Illustration ── */}
      <div className="relative w-48 h-36 mx-auto mb-5 flex items-center justify-center">
        <svg
          viewBox="0 0 240 180"
          className="w-full h-full overflow-visible"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          {/* Base Platform Shadow */}
          <ellipse
            cx="120"
            cy="150"
            rx="75"
            ry="24"
            className="fill-black/[0.04] dark:fill-black/30"
          />

          {/* Main Isometric Storage Unit Outer Body */}
          <motion.g
            animate={{
              y: isDragOver ? -8 : 0,
            }}
            transition={{ type: "spring", stiffness: 300, damping: 20 }}
          >
            {/* Main Chassis Box (Isometric) */}
            <path
              d="M 60 70 L 135 35 L 185 60 L 110 95 Z"
              className="fill-[#F3EEE5] dark:fill-[#202735] stroke-[#11141B] dark:stroke-white/80"
              strokeWidth="2.5"
              strokeLinejoin="round"
            />
            {/* Front Left Face */}
            <path
              d="M 60 70 L 110 95 L 110 140 L 60 115 Z"
              className="fill-white dark:fill-[#181E29] stroke-[#11141B] dark:stroke-white/80"
              strokeWidth="2.5"
              strokeLinejoin="round"
            />
            {/* Front Right Face */}
            <path
              d="M 110 95 L 185 60 L 185 105 L 110 140 Z"
              className="fill-[#EBE5DA] dark:fill-[#141923] stroke-[#11141B] dark:stroke-white/80"
              strokeWidth="2.5"
              strokeLinejoin="round"
            />

            {/* Front Panel Transparent Glass Window with Data Cubes */}
            <path
              d="M 68 79 L 105 97 L 105 125 L 68 107 Z"
              className="fill-[#E0F2FE]/70 dark:fill-[#0284c7]/20 stroke-[#0284c7]/40"
              strokeWidth="1.5"
              strokeLinejoin="round"
            />

            {/* Glowing Data Cubes inside storage window */}
            <motion.g
              animate={{
                opacity: isSimulatingUpload || isAnalyzing ? [0.4, 1, 0.4] : 0.85,
              }}
              transition={{ repeat: Infinity, duration: 1.5, ease: "easeInOut" }}
            >
              {/* Cube 1 */}
              <polygon
                points="74,96 82,92 90,96 82,100"
                className="fill-[#2dd4bf] dark:fill-[#2dd4bf] stroke-[#0f766e]"
                strokeWidth="1"
              />
              <polygon
                points="74,96 82,100 82,108 74,104"
                className="fill-[#14b8a6]"
              />
              <polygon
                points="82,100 90,96 90,104 82,108"
                className="fill-[#0d9488]"
              />

              {/* Cube 2 */}
              <polygon
                points="85,102 93,98 101,102 93,106"
                className="fill-[#38bdf8] stroke-[#0284c7]"
                strokeWidth="1"
              />
              <polygon
                points="85,102 93,106 93,114 85,110"
                className="fill-[#0ea5e9]"
              />
              <polygon
                points="93,106 101,102 101,110 93,114"
                className="fill-[#0284c7]"
              />
            </motion.g>

            {/* Side Vent Slots */}
            <line x1="165" y1="78" x2="175" y2="73" className="stroke-[#11141B] dark:stroke-white/60" strokeWidth="2" strokeLinecap="round" />
            <line x1="165" y1="86" x2="175" y2="81" className="stroke-[#11141B] dark:stroke-white/60" strokeWidth="2" strokeLinecap="round" />
            <line x1="165" y1="94" x2="175" y2="89" className="stroke-[#11141B] dark:stroke-white/60" strokeWidth="2" strokeLinecap="round" />

            {/* Storage Label Pointer Callout */}
            <line x1="185" y1="75" x2="210" y2="75" className="stroke-[#9E968B] dark:stroke-gray-500" strokeWidth="1.2" />
            <text
              x="214"
              y="78"
              className="text-[9px] font-mono font-bold fill-[#78716A] dark:fill-gray-400 tracking-wider"
            >
              STORAGE
            </text>

            {/* Top Ingestion Tower with Vertical Document Receiver */}
            <g transform="translate(15, -12)">
              <path
                d="M 90 40 L 125 24 L 140 32 L 105 48 Z"
                className="fill-[#FFFFFF] dark:fill-[#2A3345] stroke-[#11141B] dark:stroke-white/80"
                strokeWidth="2"
                strokeLinejoin="round"
              />
              <path
                d="M 90 40 L 105 48 L 105 78 L 90 70 Z"
                className="fill-[#F5EFE6] dark:fill-[#222A3A] stroke-[#11141B] dark:stroke-white/80"
                strokeWidth="2"
                strokeLinejoin="round"
              />
              <path
                d="M 105 48 L 140 32 L 140 62 L 105 78 Z"
                className="fill-[#E5DFD4] dark:fill-[#1A212E] stroke-[#11141B] dark:stroke-white/80"
                strokeWidth="2"
                strokeLinejoin="round"
              />
              {/* Receiver Slot Opening */}
              <ellipse
                cx="115"
                cy="36"
                rx="14"
                ry="4"
                className="fill-[#11141B] dark:fill-black/60"
              />
            </g>

            {/* ── Dynamic Floating Document Entering the Tower ── */}
            <motion.g
              animate={{
                y: isDragOver ? [0, -14, 0] : isSimulatingUpload ? [-20, 20] : [-4, 4, -4],
                opacity: isSimulatingUpload ? [1, 0.4] : 1,
              }}
              transition={{
                duration: isSimulatingUpload ? 0.7 : 3,
                repeat: Infinity,
                ease: "easeInOut",
              }}
            >
              {/* Document Sheet (Isometric Angle) */}
              <polygon
                points="120,4 140,-6 148,8 128,18"
                className="fill-white dark:fill-gray-100 stroke-[#C15F3C]"
                strokeWidth="2"
                strokeLinejoin="round"
              />
              {/* Document Text Lines */}
              <line x1="125" y1="5" x2="135" y2="0" stroke="#C15F3C" strokeWidth="1.5" strokeLinecap="round" />
              <line x1="127" y1="9" x2="137" y2="4" stroke="#C15F3C" strokeWidth="1.5" strokeLinecap="round" />
              <line x1="129" y1="13" x2="135" y2="10" stroke="#C15F3C" strokeWidth="1.5" strokeLinecap="round" />
            </motion.g>

            {/* Luminous Upload Energy Beams when hovering or uploading */}
            <AnimatePresence>
              {(isDragOver || isSimulatingUpload) && (
                <motion.g
                  initial={{ opacity: 0, scaleY: 0 }}
                  animate={{ opacity: 1, scaleY: 1 }}
                  exit={{ opacity: 0, scaleY: 0 }}
                  style={{ transformOrigin: "130px 45px" }}
                >
                  <line
                    x1="130"
                    y1="45"
                    x2="130"
                    y2="5"
                    stroke="#C15F3C"
                    strokeWidth="2.5"
                    strokeDasharray="4 4"
                    className="animate-pulse"
                  />
                  <circle cx="130" cy="10" r="3" fill="#C15F3C" />
                </motion.g>
              )}
            </AnimatePresence>
          </motion.g>
        </svg>
      </div>

      {/* ── Text Instructions & State Description ── */}
      <div className="space-y-2">
        <h4 className="text-base sm:text-lg font-bold tracking-tight text-[#11141B] dark:text-white">
          {isDragOver ? "Drop resume to ingest" : "Drop files to upload"}
        </h4>
        <p className="text-xs font-medium text-[#78716A] dark:text-gray-400 max-w-sm mx-auto">
          PNG, JPG or PDF, up to {maxSizeMB} MB each.
        </p>
      </div>

      {/* ── Primary Action Button ── */}
      <div className="mt-5">
        <motion.button
          type="button"
          whileHover={{ scale: 1.04 }}
          whileTap={{ scale: 0.96 }}
          onClick={(e) => {
            e.stopPropagation();
            fileInputRef.current?.click();
          }}
          className="inline-flex items-center gap-2 px-6 py-2.5 rounded-full text-xs font-bold text-white shadow-md shadow-black/10 dark:shadow-white/5 transition-all cursor-pointer bg-[#11141B] hover:bg-[#2A303C] dark:bg-white dark:text-[#11141B] dark:hover:bg-gray-200"
        >
          <Upload className="w-3.5 h-3.5" />
          <span>Browse files</span>
        </motion.button>
      </div>

      {/* ── Active File Upload / Ingested Preview Card ── */}
      <AnimatePresence>
        {selectedFile && (
          <motion.div
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -15 }}
            onClick={(e) => e.stopPropagation()}
            className="mt-6 p-4 rounded-2xl border text-left bg-white/95 dark:bg-[#1A202C] shadow-lg border-[#D7D0C4] dark:border-white/10 max-w-md mx-auto relative overflow-hidden cursor-default"
          >
            {/* Progress Bar Track */}
            {isSimulatingUpload && (
              <div className="absolute top-0 left-0 right-0 h-1 bg-gray-200 dark:bg-gray-700">
                <motion.div
                  className="h-full bg-[#C15F3C]"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
            )}

            <div className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-3 min-w-0">
                <div className="w-10 h-10 rounded-xl bg-[#C15F3C]/10 text-[#C15F3C] flex items-center justify-center shrink-0">
                  <FileText className="w-5 h-5" />
                </div>
                <div className="min-w-0">
                  <p className="text-xs font-bold truncate text-[#11141B] dark:text-white">
                    {selectedFile.name}
                  </p>
                  <p className="text-[11px] text-[#78716A] dark:text-gray-400">
                    {(selectedFile.size / 1024).toFixed(1)} KB •{" "}
                    {isSimulatingUpload ? `Ingesting (${uploadProgress}%)` : "Ready for DeepSeek AI"}
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                {!isSimulatingUpload && (
                  <span className="inline-flex items-center gap-1 text-[11px] font-bold text-emerald-600 dark:text-emerald-400">
                    <CheckCircle2 className="w-4 h-4" />
                    <span>Loaded</span>
                  </span>
                )}
                <button
                  type="button"
                  onClick={handleRemove}
                  className="p-1.5 rounded-lg text-gray-400 hover:text-rose-500 hover:bg-rose-500/10 transition-colors"
                  title="Remove file"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export default IllosUploadDropzone;
