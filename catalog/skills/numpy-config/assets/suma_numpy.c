// skill: numpy-config
// danaco-id: danaco-id-0804
// program: numpy-config
// plik: assets/suma_numpy.c
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <numpy/arrayobject.h>

static PyObject *suma(PyObject *self, PyObject *args) {
    PyArrayObject *tablica;
    if (!PyArg_ParseTuple(args, "O!", &PyArray_Type, &tablica)) return NULL;
    double razem = 0, *dane = (double *)PyArray_DATA(tablica);
    npy_intp n = PyArray_SIZE(tablica);
    for (npy_intp i = 0; i < n; i++) razem += dane[i];
    return PyFloat_FromDouble(razem);
}

static PyMethodDef metody[] = {{"suma", suma, METH_VARARGS, "Suma tablicy"}, {NULL, NULL, 0, NULL}};
static struct PyModuleDef modul = {PyModuleDef_HEAD_INIT, "suma_numpy", NULL, -1, metody};

PyMODINIT_FUNC PyInit_suma_numpy(void) {
    import_array();
    return PyModule_Create(&modul);
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `numpy-config` · danaco-id-0804 · plik `assets/suma_numpy.c`
