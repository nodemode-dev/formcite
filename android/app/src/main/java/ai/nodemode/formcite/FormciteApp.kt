package ai.nodemode.formcite

import android.app.Application

class FormciteApp : Application() {
    val engine: Engine by lazy { Engine(this) }
}
