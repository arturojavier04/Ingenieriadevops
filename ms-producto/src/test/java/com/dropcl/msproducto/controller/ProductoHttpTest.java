package com.dropcl.msproducto.controller;

import com.dropcl.msproducto.dto.ActualizarProductoDTO;
import com.dropcl.msproducto.dto.CrearCategoriaDTO;
import com.dropcl.msproducto.dto.CrearProductoDTO;
import com.dropcl.msproducto.dto.CrearTallaDTO;
import com.dropcl.msproducto.exception.GlobalExceptionHandler;
import com.dropcl.msproducto.model.Categoria;
import com.dropcl.msproducto.model.Producto;
import com.dropcl.msproducto.model.Talla;
import com.dropcl.msproducto.service.ProductoService;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;

import java.util.List;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

class ProductoHttpTest {
    private static final String API = "/api/productos";
    private final ProductoService service = mock(ProductoService.class);
    private final Categoria categoria = Categoria.builder().id(5L).nombre("Calzado").build();
    private final Producto producto = Producto.builder().id(12L).nombre("Zapato").categoria(categoria).build();
    private final MockMvc mvc =
            MockMvcBuilders.standaloneSetup(new ProductoController(service))
                    .setControllerAdvice(new GlobalExceptionHandler()).build();

    @Test
    void creaProductoYValidaCamposInvalidosAntesDeInvocarServicio() throws Exception {
        when(service.crearProducto(any(CrearProductoDTO.class))).thenReturn(producto);
        mvc.perform(post(API).contentType(MediaType.APPLICATION_JSON).content("""
                {"nombre":"Zapato","marca":"Marca","precioBase":1200,"modelo":"M1","categoriaId":5}
                """))
                .andExpect(status().isCreated()).andExpect(jsonPath("$.id").value(12));
        mvc.perform(post(API).contentType(MediaType.APPLICATION_JSON).content("""
                {"nombre":"","marca":"Marca","precioBase":0,"modelo":"M1"}
                """))
                .andExpect(status().isBadRequest()).andExpect(jsonPath("$.nombre").exists())
                .andExpect(jsonPath("$.precioBase").exists()).andExpect(jsonPath("$.categoriaId").exists());
        verify(service, times(1)).crearProducto(any(CrearProductoDTO.class));
    }

    @Test
    void creaCategoriaYDevuelve404SiNoExiste() throws Exception {
        when(service.crearCategoria(any(CrearCategoriaDTO.class))).thenReturn(categoria);
        when(service.obtenerCategoriaPorId(5L)).thenReturn(categoria);
        when(service.obtenerCategoriaPorId(99L)).thenThrow(new RuntimeException("Categoría inexistente"));
        mvc.perform(post(API + "/categorias").contentType(MediaType.APPLICATION_JSON)
                .content("{\"nombre\":\"Calzado\"}"))
                .andExpect(status().isCreated()).andExpect(jsonPath("$.id").value(5));
        mvc.perform(get(API + "/categorias/5"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.nombre").value("Calzado"));
        mvc.perform(get(API + "/categorias/99")).andExpect(status().isNotFound());
    }

    @Test
    void consultaProductoYFiltrosPorHttp() throws Exception {
        when(service.obtenerProductoPorId(12L)).thenReturn(producto);
        when(service.obtenerPorCategoria(5L)).thenReturn(List.of(producto));
        when(service.obtenerPorMarca("Marca")).thenReturn(List.of(producto));
        when(service.buscarPorNombre("Zap")).thenReturn(List.of(producto));
        mvc.perform(get(API + "/12")).andExpect(status().isOk()).andExpect(jsonPath("$.id").value(12));
        mvc.perform(get(API + "/categoria/5")).andExpect(status().isOk()).andExpect(jsonPath("$[0].id").value(12));
        mvc.perform(get(API + "/marca/Marca")).andExpect(status().isOk()).andExpect(jsonPath("$[0].id").value(12));
        mvc.perform(get(API + "/buscar").param("nombre", "Zap"))
                .andExpect(status().isOk()).andExpect(jsonPath("$[0].id").value(12));
    }

    @Test
    void actualizaProductoYCambiaSuEstado() throws Exception {
        when(service.actualizarProducto(eq(12L), any(ActualizarProductoDTO.class))).thenReturn(producto);
        when(service.actualizarProducto(eq(99L), any(ActualizarProductoDTO.class)))
                .thenThrow(new RuntimeException("Producto inexistente"));
        when(service.cambiarEstado(12L, "AGOTADO")).thenReturn(
                Producto.builder().id(12L).estado(Producto.EstadoProducto.AGOTADO).build());
        mvc.perform(put(API + "/12").contentType(MediaType.APPLICATION_JSON).content("{\"nombre\":\"Zapato\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.id").value(12));
        mvc.perform(put(API + "/99").contentType(MediaType.APPLICATION_JSON).content("{}"))
                .andExpect(status().isNotFound());
        mvc.perform(put(API + "/12").contentType(MediaType.APPLICATION_JSON).content("{\"precioBase\":-1}"))
                .andExpect(status().isBadRequest()).andExpect(jsonPath("$.precioBase").exists());
        mvc.perform(patch(API + "/12/estado").param("estado", "AGOTADO"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.estado").value("AGOTADO"));
    }

    @Test
    void gestionaTallasYRechazaTipoInvalido() throws Exception {
        var talla = Talla.builder().id(3L).valor("42").tipoTalla(Talla.TipoTalla.CALZADO_EU).build();
        when(service.agregarTalla(any(CrearTallaDTO.class))).thenReturn(talla)
                .thenThrow(new RuntimeException("Talla duplicada"));
        when(service.obtenerTallasPorProducto(12L)).thenReturn(List.of(talla));
        when(service.obtenerTallasDisponibles(12L)).thenReturn(List.of(talla));
        String json = "{\"valor\":\"42\",\"tipoTalla\":\"CALZADO_EU\",\"productoId\":12}";
        mvc.perform(post(API + "/tallas").contentType(MediaType.APPLICATION_JSON).content(json))
                .andExpect(status().isCreated()).andExpect(jsonPath("$.id").value(3));
        mvc.perform(post(API + "/tallas").contentType(MediaType.APPLICATION_JSON).content(json))
                .andExpect(status().isConflict());
        mvc.perform(post(API + "/tallas").contentType(MediaType.APPLICATION_JSON)
                .content(json.replace("CALZADO_EU", "INVALIDO")))
                .andExpect(status().isBadRequest()).andExpect(jsonPath("$.tipoTalla").exists());
        mvc.perform(get(API + "/12/tallas")).andExpect(status().isOk()).andExpect(jsonPath("$[0].id").value(3));
        mvc.perform(get(API + "/12/tallas/disponibles")).andExpect(status().isOk())
                .andExpect(jsonPath("$[0].id").value(3));
        mvc.perform(delete(API + "/tallas/3")).andExpect(status().isOk());
        verify(service).eliminarTalla(3L);
        verify(service, times(2)).agregarTalla(any(CrearTallaDTO.class));
    }

    @Test
    void excepcionNoControladaProduce500() throws Exception {
        when(service.obtenerTodos()).thenThrow(new IllegalStateException("Fallo de prueba"));
        mvc.perform(get(API)).andExpect(status().isInternalServerError()).andExpect(jsonPath("$.error").exists());
    }

}
