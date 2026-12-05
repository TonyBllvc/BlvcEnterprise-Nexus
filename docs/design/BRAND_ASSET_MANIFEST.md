# Brand asset manifest and stable paths

The application must use stable logical asset paths, whether or not the final image files are present yet. Owner supplies final logos/icons. Use a central asset registry with PNG preference and JPG fallback, and a graceful missing-asset fallback.

```text
apps/web/public/brand/
  favicon/index.png | index.jpg
  general_brand/index.png | index.jpg
  blvc_trader_brand/index.png | index.jpg
  blvc_vision_brand/index.png | index.jpg
  blvc_scope_brand/index.png | index.jpg
  soul_04_brand/index.png | index.jpg
  soul_05_brand/index.png | index.jpg
```

For custom icons, reserve a separate owner-managed path such as `brand/icons/` or the agreed custom SVG asset folder. Do not substitute another icon package. Standard interface icons use Lucide; custom product marks use owner-provided SVG/image assets.

A registry maps logical IDs (`favicon`, `general`, `trader`, `vision`, `scope`, `soul04`, `soul05`) to stable paths. Components must reference IDs, not repeat paths. Changing an image at its stable path should update every use.

If an asset is missing, show the approved text/monogram fallback and log a non-critical asset warning. Do not crash the shell.
