; skill: gimp · danaco-id: danaco-id-0564 · program: gimp · plik: scripts/retusz.scm
; retusz.scm
(define (retusz wej wyj)
  (let* ((img (car (gimp-file-load RUN-NONINTERACTIVE wej)))
         (w (vector-ref (car (gimp-image-get-selected-drawables img)) 0)))
    (gimp-drawable-levels w HISTOGRAM-VALUE 0.05 0.95 TRUE 1.1 0.0 1.0 TRUE)
    (gimp-drawable-merge-new-filter w "gegl:unsharp-mask" 0 LAYER-MODE-REPLACE 1.0 "std-dev" 2.0 "scale" 0.8)
    (file-jpeg-export #:run-mode RUN-NONINTERACTIVE #:image img #:file wyj #:quality 0.85)
    (gimp-image-delete img)))
(define (rozmyj wej wyj sigma)
  (let* ((img (car (gimp-file-load RUN-NONINTERACTIVE wej)))
         (w (vector-ref (car (gimp-image-get-selected-drawables img)) 0)))
    (gimp-drawable-merge-new-filter w "gegl:gaussian-blur" 0 LAYER-MODE-REPLACE 1.0 "std-dev-x" sigma "std-dev-y" sigma)
    (file-png-export #:run-mode RUN-NONINTERACTIVE #:image img #:file wyj)
    (gimp-image-delete img)))
; © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
