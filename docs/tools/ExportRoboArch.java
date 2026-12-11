import java.nio.file.Path;
import java.nio.file.Files;
import java.util.List;
import com.google.inject.Injector;
import circus.robocalc.roboarch.RoboArchFactory;
import circus.robocalc.roboarch.PlanningLayer;
import circus.robocalc.roboarch.textual.services.RoboArchGrammarAccess;
import org.eclipse.xtext.parser.IParser;

import circus.robocalc.roboarch.RoboArchPackage;
import circus.robocalc.roboarch.textual.RoboArchStandaloneSetup;
import circus.robocalc.robochart.RoboChartPackage;
import circus.robocalc.robochart.textual.RoboChartStandaloneSetup;
import org.eclipse.emf.common.util.URI;
import org.eclipse.emf.ecore.resource.Resource;
import org.eclipse.emf.ecore.resource.URIConverter;
import org.eclipse.emf.ecore.util.EcoreUtil;
import org.eclipse.emf.ecore.xmi.impl.XMIResourceFactoryImpl;
import org.eclipse.epsilon.emc.emf.InMemoryEmfModel;
import org.eclipse.epsilon.etl.EtlModule;
import org.eclipse.xtext.resource.XtextResourceSet;
import org.eclipse.xtext.validation.CheckMode;
import org.eclipse.xtext.validation.IResourceValidator;
import org.eclipse.xtext.diagnostics.Severity;

/** Run RoboTool's MAPLE-K transformation without starting the Eclipse editor. */
class ExportRoboArch {
    static URI file(Path path) {
        return URI.createFileURI(path.toAbsolutePath().toString());
    }

    static void attachComponents(Injector arch, Resource input, Path directory) throws Exception {
        var system = (circus.robocalc.roboarch.System) input.getContents().get(0);
        var knowledgeFile = directory.resolve("Knowledge.rac");
        var knowledge = input.getResourceSet().getResource(file(knowledgeFile), true);
        if (!knowledge.getErrors().isEmpty()) throw new IllegalArgumentException(knowledge.getErrors().toString());
        var declarations = (circus.robocalc.roboarch.System) knowledge.getContents().get(0);
        system.getDefinitions().addAll(List.copyOf(declarations.getDefinitions()));

        input.getResourceSet().getResources().remove(knowledge);

        var layer = (PlanningLayer) system.getLayers().get(0);
        var pattern = RoboArchFactory.eINSTANCE.createMAPLEK();
        layer.setPattern(pattern);
        var parser = arch.getInstance(IParser.class);
        var grammar = arch.getInstance(RoboArchGrammarAccess.class);
        for (var role : List.of("Monitor", "Analyse", "Plan", "Legitimate", "Execute")) {
            var path = directory.resolve(role + ".rac");
            var rule = grammar.getGrammar().getRules().stream()
                .filter(r -> r.getName().equals(role + "Component")).findFirst().orElseThrow();
            try (var reader = Files.newBufferedReader(path)) {
                var parsed = parser.parse((org.eclipse.xtext.ParserRule) rule, reader);
                for (var error : parsed.getSyntaxErrors())
                    throw new IllegalArgumentException(path + ":" + error.getStartLine() + " " + error.getSyntaxErrorMessage());
                pattern.eSet(pattern.eClass().getEStructuralFeature(role.toLowerCase(java.util.Locale.ROOT)),
                             parsed.getRootASTElement());
            }
        }
    }

    public static void main(String[] args) throws Exception {
        Path source = Path.of(args[0]), rules = Path.of(args[1]), output = Path.of(args[2]);
        var chart = new RoboChartStandaloneSetup().createInjectorAndDoEMFRegistration();
        var arch = new RoboArchStandaloneSetup().createInjectorAndDoEMFRegistration();
        Resource.Factory.Registry.INSTANCE.getExtensionToFactoryMap().put("xmi", new XMIResourceFactoryImpl());

        URI plugin = URI.createURI("platform:/plugin/circus.robocalc.robochart.textual/");
        URIConverter.URI_MAP.put(plugin, file(rules).appendSegment(""));
        var resources = arch.getInstance(XtextResourceSet.class);
        var library = resources.getResource(plugin.appendSegments(new String[]{"lib", "robochart", "core.rct"}), true);
        var input = resources.getResource(file(source), true);
        attachComponents(arch, input, source.resolveSibling("components"));
        ((org.eclipse.xtext.resource.XtextResource) input).relink();
        EcoreUtil.resolveAll(resources);
        if (!input.getErrors().isEmpty()) throw new IllegalArgumentException(input.getErrors().toString());

        var issues = arch.getInstance(IResourceValidator.class).validate(input, CheckMode.ALL, null);
        for (var issue : issues) {
            if (issue.getSeverity() == Severity.ERROR) throw new IllegalArgumentException(issue.toString());
        }
        // The editor opens a complete System at its default grammar entry point.
        try (var stream = Files.newOutputStream(output.resolveSibling(source.getFileName()))) {
            input.save(stream, java.util.Map.of());
        }
        var name = source.getFileName().toString().replaceFirst("\\.rac$", ".xmi");
        var target = chart.getInstance(XtextResourceSet.class).createResource(file(output.resolve(name)));
        var transform = new EtlModule();
        transform.parse(rules.resolve("erules/RA2RC.etl").toFile());
        if (!transform.getParseProblems().isEmpty()) throw new IllegalStateException(transform.getParseProblems().toString());
        var models = transform.getContext().getModelRepository();
        models.addModel(new InMemoryEmfModel("RoboArch", input, RoboArchPackage.eINSTANCE, RoboChartPackage.eINSTANCE));
        var result = new InMemoryEmfModel("RoboChart", target, RoboChartPackage.eINSTANCE);
        // The upstream post-rule moves packages between resources while iterating.
        result.setCachingEnabled(false);
        models.addModel(result);
        models.addModel(new InMemoryEmfModel("RoboChart_Lib", library, RoboChartPackage.eINSTANCE));
        transform.execute();
    }
}
