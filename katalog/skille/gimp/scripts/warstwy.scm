; skill: gimp · danaco-id: danaco-id-0564 · program: gimp · plik: scripts/warstwy.scm
; warstwy.scm
(define (warstwy-do-png plik katalog)
  (let* ((img (car (gimp-file-load RUN-NONINTERACTIVE plik)))
         (wynik (gimp-image-get-layers img)))
    (for-each
      (lambda (w)
        (let* ((nazwa (car (gimp-item-get-name w)))
               (nowy (car (gimp-image-new (car (gimp-drawable-get-width w)) (car (gimp-drawable-get-height w)) RGB)))
               (kopia (car (gimp-layer-new-from-drawable w nowy))))
          (gimp-image-insert-layer nowy kopia 0 0)
          (gimp-layer-set-offsets kopia 0 0)
          (file-png-export #:run-mode RUN-NONINTERACTIVE #:image nowy #:file (string-append katalog "/" nazwa ".png"))
          (gimp-image-delete nowy)))
      (vector->list (car wynik)))
    (gimp-image-delete img)))
; © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
