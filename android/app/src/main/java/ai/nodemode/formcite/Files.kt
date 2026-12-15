package ai.nodemode.formcite

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.security.KeyStore
import java.security.SecureRandom
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

object Files {
    private const val NAME_MAX = 120
    private const val TEXT_MAX = 20 * 1024 * 1024
    private val unsafe = Regex("[^A-Za-z0-9 ._()-]")
    private val kinds = mapOf(
        "application/x-bibtex" to ".bib",
        "text/x-bibtex" to ".bib",
        "application/x-research-info-systems" to ".ris",
        "application/vnd.citationstyles.csl+json" to ".json",
        "application/json" to ".json",
    )
    private val endings = setOf(".bib", ".bibtex", ".ris", ".json", ".csljson", ".txt")

    fun home(context: Context): File = File(context.filesDir, "FormCite").canonicalFile

    fun inside(context: Context, path: String): File? {
        val file = runCatching { File(path).canonicalFile }.getOrNull() ?: return null
        val root = home(context)
        return file.takeIf { it.path.startsWith(root.path + File.separator) }
    }

    fun displayName(context: Context, uri: Uri): String? = runCatching {
        context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { cursor ->
            if (cursor.moveToFirst()) cursor.getString(0) else null
        }
    }.getOrNull() ?: uri.lastPathSegment?.substringAfterLast('/')

    private fun fresh(context: Context, name: String): File {
        val inbox = File(home(context), "Inbox").apply { mkdirs() }
        val dot = name.lastIndexOf('.').takeIf { it > 0 } ?: name.length
        var target = File(inbox, name)
        var n = 2
        while (target.exists()) target = File(inbox, "${name.substring(0, dot)} ($n)${name.substring(dot)}").also { n++ }
        return target
    }

    fun bringIn(context: Context, uri: Uri, mime: String?): File? = runCatching {
        if (uri.scheme != "content") return null
        val given = displayName(context, uri)?.let { unsafe.replace(it, "_").trim('.', ' ') }.orEmpty().ifEmpty { "References" }.take(NAME_MAX)
        val ending = endings.firstOrNull { given.lowercase().endsWith(it) }
        val name = if (ending != null) given else given + (kinds[mime?.lowercase()] ?: ".txt")
        val target = fresh(context, name)
        val copied = context.contentResolver.openInputStream(uri)?.use { input -> FileOutputStream(target).use { capped(input, it) } } ?: return null
        if (copied in 1..TEXT_MAX.toLong()) target else { target.delete(); null }
    }.getOrNull()

    private fun capped(input: java.io.InputStream, out: FileOutputStream): Long {
        val buffer = ByteArray(64 * 1024)
        var total = 0L
        while (true) {
            val n = input.read(buffer)
            if (n < 0) return total
            total += n
            if (total > TEXT_MAX) return -1L
            out.write(buffer, 0, n)
        }
    }

    fun bringText(context: Context, text: String): File? = runCatching {
        if (text.isBlank() || text.length > TEXT_MAX) return null
        fresh(context, "Shared.txt").apply { writeText(text) }
    }.getOrNull()

    fun outbox(context: Context, name: String, text: String): File? = runCatching {
        val folder = File(home(context), "Exports").apply { mkdirs() }
        val clean = unsafe.replace(name, "_").trim('.', ' ').ifEmpty { "FormCite export.txt" }.take(NAME_MAX)
        File(folder, clean).apply { writeText(text) }
    }.getOrNull()

    fun copyOut(context: Context, file: File, uri: Uri): Boolean = runCatching {
        context.contentResolver.openOutputStream(uri, "wt")?.use { out -> FileInputStream(file).use { it.copyTo(out) } } != null
    }.getOrDefault(false)
}

object Secrets {
    private const val STORE = "AndroidKeyStore"
    private const val ALIAS = "formcite-provider-keys"
    private const val WRAPPED = "provider-keys.wrapped"
    private const val TAG_BITS = 128
    private const val UNOPENED = "the Android Keystore could not open the key that seals your provider keys, so they were left untouched. Clearing FormCite's storage in Android's settings removes them."

    private fun held(): SecretKey? {
        val store = KeyStore.getInstance(STORE).apply { load(null) }
        return (store.getEntry(ALIAS, null) as? KeyStore.SecretKeyEntry)?.secretKey
    }

    private fun made(): SecretKey {
        held()?.let { return it }
        val maker = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, STORE)
        maker.init(KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setKeySize(256)
            .build())
        return maker.generateKey()
    }

    fun key(context: Context): String {
        val file = File(Files.home(context).apply { mkdirs() }, WRAPPED)
        if (file.exists()) {
            val sealed = file.readBytes()
            val wrap = held() ?: throw IllegalStateException(UNOPENED)
            val opened = runCatching {
                require(sealed.size > 12)
                Cipher.getInstance("AES/GCM/NoPadding").run {
                    init(Cipher.DECRYPT_MODE, wrap, GCMParameterSpec(TAG_BITS, sealed, 0, 12))
                    doFinal(sealed, 12, sealed.size - 12)
                }
            }.getOrNull()
            if (opened == null || opened.size != 32) throw IllegalStateException(UNOPENED)
            return opened.joinToString("") { "%02x".format(it) }
        }
        val fresh = ByteArray(32).also { SecureRandom().nextBytes(it) }
        val cipher = Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.ENCRYPT_MODE, made()) }
        val sealed = cipher.iv + cipher.doFinal(fresh)
        val part = File(file.path + ".part")
        part.writeBytes(sealed)
        part.setReadable(false, false)
        part.setReadable(true, true)
        part.renameTo(file)
        return fresh.joinToString("") { "%02x".format(it) }
    }
}
