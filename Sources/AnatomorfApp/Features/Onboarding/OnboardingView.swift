import SwiftUI

public struct OnboardingView: View {
    public let onFinish: () -> Void
    @State private var pageIndex: Int = 0
    @Environment(\.colorScheme) private var colorScheme

    private struct Slide: Identifiable {
        let id: Int
        let title: String
        let description: String
        let symbol: String
    }

    private let slides: [Slide] = [
        Slide(
            id: 0,
            title: "Poznej lidské tělo",
            description: "Osm kompletních anatomických soustav – kostra, vnitřní orgány, tepny, mozek, svaly, nervy, žíly a lymfatická soustava – zcela offline.",
            symbol: "figure.stand"
        ),
        Slide(
            id: 1,
            title: "Najdi správnou strukturu",
            description: "Aplikace ti ukáže název struktury a ty ji najdeš klepnutím přímo na interaktivní vektorové ilustraci s plynulým přiblížením.",
            symbol: "hand.tap"
        ),
        Slide(
            id: 2,
            title: "Prohlédni si tělo ze všech stran",
            description: "Přepínej mezi pohledy zepředu, zezadu, z boku, vrstvami svalů a detailními řezy orgánů i mozku přímo během kvízu.",
            symbol: "rotate.3d"
        ),
        Slide(
            id: 3,
            title: "Uč se české i latinské názvosloví",
            description: "Zkoušej se v češtině, latině, angličtině nebo kombinovaně. Po každé odpovědi vždy uvidíš oba odborné názvy.",
            symbol: "character.book.closed"
        ),
        Slide(
            id: 4,
            title: "Objevuj vlastním tempem",
            description: "V režimu studia si prohlížej libovolné struktury, zapínej popisky, ukládej si záložky a vyhledávej v anatomickém slovníku.",
            symbol: "book.pages"
        )
    ]

    public init(onFinish: @escaping () -> Void) {
        self.onFinish = onFinish
    }

    public var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                TabView(selection: $pageIndex) {
                    ForEach(slides) { slide in
                        ScrollView {
                            VStack(spacing: 20) {
                                Spacer(minLength: 24)
                                ZStack {
                                    RoundedRectangle(cornerRadius: 16)
                                        .fill(AnatomorfTheme.railBackground(for: colorScheme))
                                        .frame(width: 96, height: 96)
                                    Image(systemName: slide.symbol)
                                        .font(.system(size: 42, weight: .medium))
                                        .foregroundStyle(.white)
                                }

                                Text(slide.title)
                                    .font(.title2.weight(.bold))
                                    .tracking(-0.4)
                                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                    .multilineTextAlignment(.center)
                                    .fixedSize(horizontal: false, vertical: true)

                                Text(slide.description)
                                    .font(.body)
                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                    .multilineTextAlignment(.center)
                                    .fixedSize(horizontal: false, vertical: true)
                                    .frame(maxWidth: 480)
                                    .padding(.horizontal, 28)
                                Spacer(minLength: 24)
                            }
                            .frame(maxWidth: .infinity)
                        }
                        .tag(slide.id)
                    }
                }
                .tabViewStyle(.page(indexDisplayMode: .always))

                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                HStack {
                    Text("\(pageIndex + 1) / \(slides.count)")
                        .font(AnatomorfTheme.dataFont(size: 12))
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                    Spacer()
                    Button {
                        if pageIndex < slides.count - 1 {
                            withAnimation(.easeOut(duration: 0.2)) { pageIndex += 1 }
                        } else {
                            onFinish()
                        }
                    } label: {
                        Text(pageIndex < slides.count - 1 ? "Pokračovat" : "Začít objevovat")
                            .frame(minWidth: 160)
                    }
                    .buttonStyle(ClinicalPrimaryButtonStyle())
                }
                .padding(20)
                .background(AnatomorfTheme.alabasterGround(for: colorScheme))
            }
            .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Přeskočit") {
                        onFinish()
                    }
                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                }
            }
        }
    }
}
