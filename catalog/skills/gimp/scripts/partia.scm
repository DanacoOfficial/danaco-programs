; skill: gimp · danaco-id: danaco-id-0564 · program: gimp · plik: scripts/partia.scm
; partia.scm - skala do szerokości 600 i JPEG dla plików pasujących do wzorca
(define (partia wzorzec katalog-wyj)
  (let ((pliki (car (file-glob wzorzec 1))))
    (for-each
      (lambda (plik)
        (let* ((img (car (gimp-file-load RUN-NONINTERACTIVE plik)))
               (s (car (gimp-image-get-width img)))
               (h (car (gimp-image-get-height img)))
               (nazwa (car (reverse (strbreakup plik "/")))))
          (gimp-image-scale img 600 (/ (* h 600) s))
          (gimp-image-flatten img)
          (file-jpeg-export #:run-mode RUN-NONINTERACTIVE #:image img
                            #:file (string-append katalog-wyj "/" nazwa ".jpg") #:quality 0.8)
          (gimp-image-delete img)))
      (if (vector? pliki) (vector->list pliki) pliki))))
; © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
