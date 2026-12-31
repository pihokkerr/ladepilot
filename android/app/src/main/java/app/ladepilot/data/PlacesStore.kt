package app.ladepilot.data

import android.content.Context
import kotlinx.coroutines.flow.MutableStateFlow
import org.json.JSONArray
import org.json.JSONObject

/** Recently used places (last 5) and favourites, kept on the phone. */
object PlacesStore {
    private const val PREFS = "ladepilot_places"
    private const val MAX_RECENT = 5

    val recent = MutableStateFlow<List<Place>>(emptyList())
    val favorites = MutableStateFlow<List<Place>>(emptyList())
    @Volatile private var loaded = false

    fun load(ctx: Context) {
        if (loaded) return
        val p = ctx.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        recent.value = read(p.getString("recent", null))
        favorites.value = read(p.getString("favorites", null))
        loaded = true
    }

    private fun same(a: Place, b: Place) =
        Math.abs(a.lat - b.lat) < 0.0005 && Math.abs(a.lon - b.lon) < 0.0005

    fun isFavorite(p: Place) = favorites.value.any { same(it, p) }

    fun addRecent(ctx: Context, p: Place) {
        if (p.lat.isNaN()) return
        load(ctx)
        recent.value = (listOf(p) + recent.value.filterNot { same(it, p) }).take(MAX_RECENT)
        save(ctx)
    }

    fun toggleFavorite(ctx: Context, p: Place) {
        if (p.lat.isNaN()) return
        load(ctx)
        favorites.value = if (isFavorite(p)) favorites.value.filterNot { same(it, p) } else favorites.value + p
        save(ctx)
    }

    fun removeRecent(ctx: Context, p: Place) {
        load(ctx)
        recent.value = recent.value.filterNot { same(it, p) }
        save(ctx)
    }

    private fun save(ctx: Context) {
        ctx.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
            .putString("recent", write(recent.value)).putString("favorites", write(favorites.value)).apply()
    }

    private fun write(l: List<Place>) = JSONArray().apply {
        l.forEach { put(JSONObject().put("n", it.name).put("lat", it.lat).put("lon", it.lon)) }
    }.toString()

    private fun read(s: String?): List<Place> = try {
        if (s == null) emptyList() else JSONArray(s).let { a ->
            (0 until a.length()).map { a.getJSONObject(it).let { o -> Place(o.getString("n"), o.getDouble("lat"), o.getDouble("lon")) } }
        }
    } catch (e: Exception) { emptyList() }
}
