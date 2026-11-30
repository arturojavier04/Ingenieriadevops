package com.dropcl.msproducto.service;

import com.dropcl.msproducto.dto.ActualizarProductoDTO;
import com.dropcl.msproducto.dto.CrearCategoriaDTO;
import com.dropcl.msproducto.dto.CrearProductoDTO;
import com.dropcl.msproducto.dto.CrearTallaDTO;
import com.dropcl.msproducto.model.Categoria;
import com.dropcl.msproducto.model.Producto;
import com.dropcl.msproducto.model.Talla;
import com.dropcl.msproducto.repository.CategoriaRepository;
import com.dropcl.msproducto.repository.ProductoRepository;
import com.dropcl.msproducto.repository.TallaRepository;
import com.dropcl.msproducto.service.impl.ProductoServiceImpl;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.util.List;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

class ProductoServiceImplTest {
    private final ProductoRepository productos = mock(ProductoRepository.class);
    private final CategoriaRepository categorias = mock(CategoriaRepository.class);
    private final TallaRepository tallas = mock(TallaRepository.class);
    private final ProductoServiceImpl service = new ProductoServiceImpl(productos, categorias, tallas);
    private final Categoria categoria = Categoria.builder().id(5L).nombre("Calzado").build();
    private final Producto producto = Producto.builder().id(12L).nombre("Original")
            .marca("Marca").precioBase(new BigDecimal("1000")).categoria(categoria).build();

    @Test
    void registraCategoriaUnicaYRechazaDuplicado() {
        var entrada = new CrearCategoriaDTO();
        entrada.setNombre("Calzado");
        entrada.setDescripcion("Zapatos y zapatillas");
        when(categorias.save(any(Categoria.class))).thenAnswer(call -> call.getArgument(0));
        when(categorias.existsByNombre("Calzado")).thenReturn(false, true);

        var creada = service.crearCategoria(entrada);
        assertEquals("Calzado", creada.getNombre());
        assertEquals(entrada.getDescripcion(), creada.getDescripcion());
        assertThrows(RuntimeException.class, () -> service.crearCategoria(entrada));
        verify(categorias, times(1)).save(any());
    }

    @Test
    void creaProductoAsociadoACategoriaYConSusDatos() {
        var entrada = nuevoProducto();
        when(categorias.findById(5L)).thenReturn(Optional.of(categoria));
        when(productos.save(any(Producto.class))).thenAnswer(call -> call.getArgument(0));

        var creado = service.crearProducto(entrada);
        assertAll(
                () -> assertSame(categoria, creado.getCategoria()),
                () -> assertEquals(entrada.getNombre(), creado.getNombre()),
                () -> assertEquals(entrada.getModelo(), creado.getModelo()),
                () -> assertEquals(entrada.getPrecioBase(), creado.getPrecioBase()));
        verify(productos).save(creado);
    }

    @Test
    void rechazaProductoConCategoriaInexistenteSinGuardar() {
        when(categorias.findById(5L)).thenReturn(Optional.empty());
        var error = assertThrows(RuntimeException.class, () -> service.crearProducto(nuevoProducto()));
        assertTrue(error.getMessage().contains("5"));
        verifyNoInteractions(productos);
    }

    @Test
    void consultaProductosActivaLosFiltrosCorrespondientes() {
        var encontrados = List.of(producto);
        when(productos.findAll()).thenReturn(encontrados);
        when(productos.findByCategoriaId(5L)).thenReturn(encontrados);
        when(productos.findByMarca("Marca")).thenReturn(encontrados);
        when(productos.findByNombreContainingIgnoreCase("ORI")).thenReturn(encontrados);
        when(categorias.findByActivoTrue()).thenReturn(List.of(categoria));
        when(categorias.findById(5L)).thenReturn(Optional.of(categoria));

        assertEquals(encontrados, service.obtenerTodos());
        assertEquals(encontrados, service.obtenerPorCategoria(5L));
        assertEquals(encontrados, service.obtenerPorMarca("Marca"));
        assertEquals(encontrados, service.buscarPorNombre("ORI"));
        assertEquals(List.of(categoria), service.obtenerCategorias());
        assertSame(categoria, service.obtenerCategoriaPorId(5L));
    }

    @Test
    void actualizaCadaCampoInformadoYLaCategoria() {
        var nuevaCategoria = Categoria.builder().id(8L).nombre("Otro").build();
        var entrada = new ActualizarProductoDTO();
        entrada.setNombre("Nuevo");
        entrada.setMarca("Otra");
        entrada.setDescripcion("Descripcion");
        entrada.setPrecioBase(new BigDecimal("1250"));
        entrada.setImagenUrl("/imagen.png");
        entrada.setModelo("M2");
        entrada.setCategoriaId(8L);
        when(productos.findById(12L)).thenReturn(Optional.of(producto));
        when(categorias.findById(8L)).thenReturn(Optional.of(nuevaCategoria));
        when(productos.save(producto)).thenReturn(producto);

        var actualizado = service.actualizarProducto(12L, entrada);
        assertAll(
                () -> assertEquals(entrada.getNombre(), actualizado.getNombre()),
                () -> assertEquals(entrada.getMarca(), actualizado.getMarca()),
                () -> assertEquals(entrada.getDescripcion(), actualizado.getDescripcion()),
                () -> assertEquals(entrada.getPrecioBase(), actualizado.getPrecioBase()),
                () -> assertEquals(entrada.getImagenUrl(), actualizado.getImagenUrl()),
                () -> assertEquals(entrada.getModelo(), actualizado.getModelo()),
                () -> assertSame(nuevaCategoria, actualizado.getCategoria()));
        verify(productos).save(producto);
    }

    @Test
    void conservaCamposOmitidosEnActualizacionParcial() {
        var entrada = new ActualizarProductoDTO();
        entrada.setDescripcion("Editado");
        when(productos.findById(12L)).thenReturn(Optional.of(producto));
        when(productos.save(producto)).thenReturn(producto);
        var actualizado = service.actualizarProducto(12L, entrada);
        assertEquals("Original", actualizado.getNombre());
        assertEquals("Marca", actualizado.getMarca());
        assertEquals(new BigDecimal("1000"), actualizado.getPrecioBase());
        assertSame(categoria, actualizado.getCategoria());
        assertEquals("Editado", actualizado.getDescripcion());
        verifyNoInteractions(categorias);
    }

    @Test
    void rechazaActualizarProductoInexistenteSinGuardar() {
        when(productos.findById(99L)).thenReturn(Optional.empty());
        assertThrows(RuntimeException.class, () -> service.actualizarProducto(99L, new ActualizarProductoDTO()));
        verify(productos, never()).save(any());
    }

    @Test
    void cambiaEstadoValidoYRechazaEstadoInvalido() {
        when(productos.findById(12L)).thenReturn(Optional.of(producto));
        when(productos.save(producto)).thenReturn(producto);
        assertEquals(Producto.EstadoProducto.AGOTADO, service.cambiarEstado(12L, "agotado").getEstado());
        assertThrows(RuntimeException.class, () -> service.cambiarEstado(12L, "otro"));
        assertEquals(Producto.EstadoProducto.AGOTADO, producto.getEstado());
        verify(productos, times(1)).save(producto);
    }

    @Test
    void registraTallaYRechazaDuplicadosDelMismoProducto() {
        var entrada = new CrearTallaDTO();
        entrada.setProductoId(12L);
        entrada.setValor("42");
        entrada.setTipoTalla("CALZADO_EU");
        when(productos.findById(12L)).thenReturn(Optional.of(producto));
        when(tallas.existsByProductoIdAndValor(12L, "42")).thenReturn(false, true);
        when(tallas.save(any(Talla.class))).thenAnswer(call -> call.getArgument(0));
        var talla = service.agregarTalla(entrada);
        assertSame(producto, talla.getProducto());
        assertEquals(Talla.TipoTalla.CALZADO_EU, talla.getTipoTalla());
        assertEquals("42", talla.getValor());
        assertThrows(RuntimeException.class, () -> service.agregarTalla(entrada));
        verify(tallas, times(1)).save(any());
    }

    @Test
    void consultaTallasYEliminaSoloLasExistentes() {
        var disponible = Talla.builder().id(2L).valor("42").build();
        var agotada = Talla.builder().id(3L).valor("43").disponible(false).build();
        when(tallas.findByProductoId(12L)).thenReturn(List.of(disponible, agotada));
        when(tallas.findByProductoIdAndDisponibleTrue(12L)).thenReturn(List.of(disponible));
        when(tallas.existsById(2L)).thenReturn(true);

        assertEquals(List.of(disponible, agotada), service.obtenerTallasPorProducto(12L));
        assertEquals(List.of(disponible), service.obtenerTallasDisponibles(12L));
        service.eliminarTalla(2L);
        assertThrows(RuntimeException.class, () -> service.eliminarTalla(99L));
        verify(tallas).deleteById(2L);
        verify(tallas, never()).deleteById(99L);
    }

    private CrearProductoDTO nuevoProducto() {
        var dto = new CrearProductoDTO();
        dto.setNombre("Zapatilla");
        dto.setMarca("Marca");
        dto.setPrecioBase(new BigDecimal("1200"));
        dto.setModelo("M1");
        dto.setCategoriaId(5L);
        return dto;
    }
}
