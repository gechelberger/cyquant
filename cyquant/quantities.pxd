cimport cyquant.ctypes as c
cimport cyquant.dimensions as d

cdef class SIUnit:
    cdef c.UData data

    cpdef is_of(SIUnit self, d.Dimensions dims)

    cpdef promote(SIUnit self, object value)
    cpdef demote(SIUnit self, Quantity value)

    cpdef bint compatible(SIUnit self, SIUnit other) except -1
    cpdef approx(SIUnit self, SIUnit other, double rtol=*, double atol=*)
    cpdef cmp(SIUnit self, SIUnit other)

    cpdef SIUnit exp(SIUnit self, double power)

cdef class Quantity:
    cdef c.UData udata
    cdef double c_value
    cdef object py_value

    cdef double rescale(Quantity self, const c.UData& units) except -1.0

    cpdef is_of(Quantity self, d.Dimensions dims)

    cpdef get_as(Quantity self, SIUnit units)
    cpdef round_as(Quantity self, SIUnit units, int places=*)

    cpdef Quantity cvt_to(Quantity self, SIUnit units)
    cpdef Quantity round_to(Quantity self, SIUnit units, int places=*)

    cpdef r_approx(Quantity self, Quantity other, double rtol=*)
    cpdef a_approx(Quantity self, Quantity other, double atol=*)
    cpdef q_approx(Quantity self, Quantity other, Quantity qtol)

    cpdef bint compatible(Quantity self, Quantity other) except -1

    cpdef Quantity exp(Quantity self, object power)
