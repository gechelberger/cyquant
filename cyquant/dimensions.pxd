from libc.stdint cimport int8_t

cimport cyquant.ctypes as c

cdef object exponent_to_py(int8_t twelfths)
cdef int exponent_from_py(object value) except? -128
cdef str format_ddata(const c.DData& data)

cdef class Dimensions:
    cdef c.DData data

    cpdef Dimensions exp(Dimensions self, double power)
