//! The shop's till: its toolkit, egui, opens the window through winit.
use eframe::egui;

fn main() -> eframe::Result {
    let mut sales = 0;
    eframe::run_simple_native("Till", eframe::NativeOptions::default(), move |context, _frame| {
        egui::CentralPanel::default().show(context, |ui| {
            ui.label(format!("Sales: {sales}"));
            if ui.button("Sell").clicked() {
                sales += 1;
            }
        });
    })
}
