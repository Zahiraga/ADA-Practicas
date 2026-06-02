import java.awt.*
import java.util.PriorityQueue
import javax.swing.*
import javax.swing.border.EmptyBorder
import javax.swing.border.LineBorder
import kotlin.math.max

// ==========================================
// 1. MODELO DE DATOS
// ==========================================
data class Task(val machineId: Int, val duration: Int)
typealias Job = List<Task>
data class JobShopProblem(val jobs: List<Job>, val numMachines: Int)

// ==========================================
// 2. BRANCH AND BOUND
// ==========================================
class JobShopBranchAndBound(private val problem: JobShopProblem) {

    data class State(
        val jobProgress: IntArray,
        val machineTimes: IntArray,
        val jobEndTimes: IntArray,
        val currentMakespan: Int
    ) : Comparable<State> {
        var lowerBound: Int = 0
        override fun compareTo(other: State): Int = lowerBound.compareTo(other.lowerBound)
    }

    fun solve(): Int {
        val numJobs = problem.jobs.size
        val initial = State(IntArray(numJobs), IntArray(problem.numMachines), IntArray(numJobs), 0)
        var bestMakespan = Int.MAX_VALUE
        val pq = PriorityQueue<State>()
        initial.lowerBound = lowerBound(initial)
        pq.add(initial)

        while (pq.isNotEmpty()) {
            val current = pq.poll()
            if (current.lowerBound >= bestMakespan) continue

            var isTerminal = true
            for (i in 0 until numJobs) {
                if (current.jobProgress[i] < problem.jobs[i].size) {
                    isTerminal = false
                    val task = problem.jobs[i][current.jobProgress[i]]
                    val start = max(current.machineTimes[task.machineId], current.jobEndTimes[i])
                    val end   = start + task.duration

                    val next = State(
                        current.jobProgress.clone().apply  { this[i]              = current.jobProgress[i] + 1 },
                        current.machineTimes.clone().apply { this[task.machineId] = end },
                        current.jobEndTimes.clone().apply  { this[i]              = end },
                        max(current.currentMakespan, end)
                    )
                    next.lowerBound = lowerBound(next)
                    if (next.lowerBound < bestMakespan) pq.add(next)
                }
            }
            if (isTerminal) bestMakespan = minOf(bestMakespan, current.currentMakespan)
        }
        return bestMakespan
    }

    private fun lowerBound(state: State): Int {
        var lb = state.currentMakespan
        for (i in problem.jobs.indices) {
            var remaining = state.jobEndTimes[i]
            for (j in state.jobProgress[i] until problem.jobs[i].size)
                remaining += problem.jobs[i][j].duration
            lb = max(lb, remaining)
        }
        return lb
    }
}

// ==========================================
// 3. PROGRAMACIÓN DINÁMICA
// ==========================================
class JobShopDP(private val problem: JobShopProblem) {
    private val memo = HashMap<String, Int>()

    fun solve(): Int =
        dp(IntArray(problem.jobs.size), IntArray(problem.numMachines), IntArray(problem.jobs.size))

    private fun dp(progress: IntArray, machineTimes: IntArray, jobEndTimes: IntArray): Int {
        val key = "${progress.joinToString(",")}|${machineTimes.joinToString(",")}|${jobEndTimes.joinToString(",")}"
        memo[key]?.let { return it }

        var isComplete = true
        var best = Int.MAX_VALUE

        for (i in problem.jobs.indices) {
            if (progress[i] < problem.jobs[i].size) {
                isComplete = false
                val task  = problem.jobs[i][progress[i]]
                val start = max(machineTimes[task.machineId], jobEndTimes[i])
                val end   = start + task.duration

                val sub = dp(
                    progress.clone().apply     { this[i]              = progress[i] + 1 },
                    machineTimes.clone().apply { this[task.machineId] = end },
                    jobEndTimes.clone().apply  { this[i]              = end }
                )
                best = minOf(best, max(end, sub))
            }
        }

        val result = if (isComplete) 0 else best
        memo[key] = result
        return result
    }
}

// ==========================================
// 4. INTERFAZ GRÁFICA MODULAR Y ESTILIZADA
// ==========================================
class JobShopUI(private val problem: JobShopProblem) : JFrame("Job-Shop Scheduling Solver") {

    init {
        defaultCloseOperation = EXIT_ON_CLOSE
        setSize(750, 480)
        setLocationRelativeTo(null)

        // Paleta de colores minimalista y tipografías limpias
        val colorFondo = Color(0xF8F9FA)      // Gris claro limpio
        val colorTexto = Color(0x212529)      // Gris oscuro profesional
        val colorBorde = Color(0xDEE2E6)      // Línea de división sutil
        val fuenteTitulo = Font("Segoe UI", Font.BOLD, 16)
        val fuenteConsola = Font("Consolas", Font.PLAIN, 14)

        contentPane.background = colorFondo
        layout = BorderLayout(20, 20)
        (contentPane as JPanel).border = EmptyBorder(25, 25, 25, 25)

        // Panel Superior: Título descriptivo
        val panelHeader = JPanel(GridLayout(2, 1, 0, 5)).apply {
            isOpaque = false
            add(JLabel("Job-Shop Scheduling", JLabel.CENTER).apply {
                font = Font("Segoe UI", Font.BOLD, 24)
                foreground = colorTexto
            })
            add(JLabel("Instancia de Google OR-Tools — Makespan óptimo esperado: 11", JLabel.CENTER).apply {
                font = Font("Segoe UI", Font.PLAIN, 13)
                foreground = Color(0x6C757D)
            })
        }
        add(panelHeader, BorderLayout.NORTH)

        // Panel Central: Espacio dividido para los dos enfoques
        val panelAlgoritmos = JPanel(GridLayout(1, 2, 20, 0)).apply { isOpaque = false }

        // Función modular para evitar repetir código estético entre bloques
        fun crearBloqueAlgoritmo(titulo: String, ejecutarCalculo: () -> Pair<Int, Long>): JPanel {
            val areaResultado = JTextArea("Presiona ejecutar para comenzar...\n").apply {
                font = fuenteConsola
                isEditable = false
                background = Color.WHITE
                margin = Insets(15, 15, 15, 15)
            }

            val botonAccion = JButton("Ejecutar Algoritmo").apply {
                font = Font("Segoe UI", Font.BOLD, 13)
                isFocusable = false
            }

            botonAccion.addActionListener {
                botonAccion.isEnabled = false
                areaResultado.text = "Calculando solución óptima...\n"

                // Procesamiento secundario en segundo plano para proteger la UI
                Thread {
                    val (makespan, tiempo) = ejecutarCalculo()
                    SwingUtilities.invokeLater {
                        areaResultado.text = """
                            |  RESULTADOS:
                            |  -----------------------
                            |  • Makespan: $makespan
                            |  • Tiempo:   $tiempo ms
                            |  
                            |  ${if (makespan == 11) "✅ Solución Óptima" else "⚠️ Desviación detectada"}
                        """.trimMargin()
                        botonAccion.isEnabled = true
                    }
                }.start()
            }

            return JPanel(BorderLayout()).apply {
                background = Color.WHITE
                border = LineBorder(colorBorde, 1, true)

                // Sub-encabezado de la tarjeta
                val panelTituloTarjeta = JPanel(BorderLayout()).apply {
                    background = Color(0xF1F3F5)
                    border = EmptyBorder(10, 15, 10, 15)
                    add(JLabel(titulo).apply { font = fuenteTitulo; foreground = colorTexto }, BorderLayout.WEST)
                }

                add(panelTituloTarjeta, BorderLayout.NORTH)
                add(JScrollPane(areaResultado).apply { border = BorderFactory.createEmptyBorder() }, BorderLayout.CENTER)

                val panelBotonContainer = JPanel(BorderLayout()).apply {
                    isOpaque = false
                    border = EmptyBorder(12, 12, 12, 12)
                    add(botonAccion, BorderLayout.CENTER)
                }
                add(panelBotonContainer, BorderLayout.SOUTH)
            }
        }

        // Creación de las tarjetas usando la función anterior
        val tarjetaDP = crearBloqueAlgoritmo("Programación Dinámica") {
            val inicio = System.currentTimeMillis()
            val res = JobShopDP(problem).solve()
            Pair(res, System.currentTimeMillis() - inicio)
        }

        val tarjetaBB = crearBloqueAlgoritmo("Branch and Bound") {
            val inicio = System.currentTimeMillis()
            val res = JobShopBranchAndBound(problem).solve()
            Pair(res, System.currentTimeMillis() - inicio)
        }

        panelAlgoritmos.add(tarjetaDP)
        panelAlgoritmos.add(tarjetaBB)
        add(panelAlgoritmos, BorderLayout.CENTER)
    }
}

// ==========================================
// 5. PUNTO DE ENTRADA
// ==========================================
fun main() {
    val jobs = listOf(
        listOf(Task(0, 3), Task(1, 2), Task(2, 2)),
        listOf(Task(0, 2), Task(2, 1), Task(1, 4)),
        listOf(Task(1, 4), Task(2, 3))
    )
    val problem = JobShopProblem(jobs, numMachines = 3)

    SwingUtilities.invokeLater {
        JobShopUI(problem).isVisible = true
    }
}