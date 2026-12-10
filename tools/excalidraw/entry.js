// Bundled by esbuild into bundle.js (not committed). Exposes the Excalidraw functions to render.mjs.
import { convertToExcalidrawElements, exportToSvg, serializeAsJSON } from "@excalidraw/excalidraw";
window.EXR = { convertToExcalidrawElements, exportToSvg, serializeAsJSON };
window.EXR_READY = true;
