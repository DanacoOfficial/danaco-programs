; skill: gimp · danaco-id: danaco-id-0564 · program: gimp · plik: scripts/kompozycja.scm
; kompozycja.scm - plansza 800x400: tlo, tekst, cien GEGL; zapis XCF i PNG
(define (plansza napis wyj-xcf wyj-png)
  (let* ((img (car (gimp-image-new 800 400 RGB)))
         (tlo (car (gimp-layer-new img "tlo" 800 400 RGB-IMAGE 100 LAYER-MODE-NORMAL))))
    (gimp-image-insert-layer img tlo 0 0)
    (gimp-context-set-foreground '(30 58 138))
    (gimp-drawable-fill tlo FILL-FOREGROUND)
    (gimp-context-set-foreground '(255 255 255))
    (let* ((font (car (gimp-font-get-by-name "DejaVu Sans Bold")))
           (tekst (car (gimp-text-font img -1 0 0 napis 0 TRUE 72 font))))
      (gimp-item-set-name tekst "napis")
      (gimp-layer-set-offsets tekst 60 150)
      (gimp-drawable-merge-new-filter tekst "gegl:dropshadow" 0 LAYER-MODE-REPLACE 1.0
        "x" 6.0 "y" 6.0 "radius" 8.0 "opacity" 0.9))
    (gimp-xcf-save RUN-NONINTERACTIVE img wyj-xcf)
    (let ((kopia (car (gimp-image-duplicate img))))
      (gimp-image-flatten kopia)
      (file-png-export #:run-mode RUN-NONINTERACTIVE #:image kopia #:file wyj-png)
      (gimp-image-delete kopia))
    (gimp-image-delete img)))
; © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
