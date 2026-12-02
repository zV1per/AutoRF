import logging
from typing import Dict, Any

# test git management
# this is added for testing git management
# Import custom modules
from modules.utils.yaml_config_manager import YAMLConfigManager

from modules.utils.llm_interface import OpenAILLMInterface, GetLLMInterface

from modules.demand_translator import DemandTranslator
from modules.design_proposer import DesignProposer
from modules.literature_learner import DesignLitSummary
from modules.design_maker import DesignMaker

from modules.utils.custom_logger import setup_logger


class MetasurfaceDesignAutomation:
    """
    Orchestrates the entire metasurface design automation process.
    """

    def __init__(self, model_name="o1", config_name: str = "system_config"):
        """
        Initialize the design automation system.

        :param config_name: Path to the configuration file
        """
        self.logger = setup_logger()
        self.logger.info(f"Initializing design automation system...")

        # Load configuration
        self.config = YAMLConfigManager().load_config(config_name)

        # Initialize LLM interfaces
        # Initialize LLM interfaces
        self.llm_interface = GetLLMInterface(
            model_name="deepseek-flash", model_provider="OpenAI"
        )

        self.llm_interface_o1 = GetLLMInterface(
            model_name="deepseek-v4-pro", model_provider="OpenAI"
        )

        # Initialize modules
        self.demand_translator = DemandTranslator(self.llm_interface)

        self.design_proposer = DesignProposer(
            llm_interface=self.llm_interface_o1,
        )
        self.design_maker = DesignMaker(
            llm_interface=self.llm_interface,
            llm_interface_o1=self.llm_interface_o1,
            simulation_params={},
        )

    def get_design_proposal(self, natural_language_demand: str) -> Dict[str, Any]:
        # Translate demand to specifications
        metasurface_spec = self.demand_translator.translate_demand(
            natural_language_demand
        )

        # Propose initial design
        template_info, design_proposal = self.design_proposer.propose_design(
            metasurface_spec
        )

        return template_info, design_proposal, metasurface_spec

    def get_final_design(
        self, template_info, design_proposal, metasurface_spec, design_id
    ):
        self.logger.debug(f"Start making the design based on {design_proposal}.")
        try:
            if len(design_proposal.mismatched_spec) == 0:
                self.logger.info("Design proposal says perfect match found.")
                return template_info

            # Tune design
            final_design = self.design_maker.make_design(
                template_info, design_proposal, metasurface_spec, design_id=design_id
            )

            return final_design

        except Exception as e:
            self.logger.error(f"Metasurface design automation failed: {e}")
            raise e

    def automate_design(
        self, natural_language_demand: str, design_id: int = 1
    ) -> Dict[str, Any]:
        """
        End-to-end metasurface design automation.

        :param natural_language_demand: User's high-level design requirements
        :return: Final optimized metasurface design
        """
        try:

            # Get design proposal and specifications
            template_info, design_proposal, metasurface_spec = self.get_design_proposal(
                natural_language_demand
            )

            if len(design_proposal.mismatched_spec) == 0:
                self.logger.info("Design proposal says perfect match found.")
                return template_info

            # Tune design
            final_design = self.design_maker.make_design(
                template_info, design_proposal, metasurface_spec, design_id=design_id
            )

            return final_design

        except Exception as e:
            self.logger.error(f"Metasurface design automation failed: {e}")
            raise e


def main():
    # Example usage
    design_system = MetasurfaceDesignAutomation()

    # Example user demand
    user_demands = YAMLConfigManager().load_config("user_demands")
    test_case_num = 1

    # Take a few examples from the user demands
    for i in range(test_case_num):
        user_demand = user_demands["my_examples"][i]["demand"]

        # =========== specify your own user demand below  ==============
        # user_demand = "Design a reflective passive metasurface for 120GHz band subTHz wireless coverage enhancement, using paper as substrate."
        # user_demand = "Design a reflective passive metasurface for 79GHz mmWave sensing, using FR4 as substrate."
        # user_demand = "Design a 2.4GHz patch antenna."
        # user_demand = "Design a programmable metasurface for 2.4GHz phase control of reflected signals for beamforming based wireless coverage extension."
        # user_demand = "Design a metasurface for 79GHz WiFi beamforming using phase control. It should be transmissive, low loss, and low-cost."
        user_demand = "Design a folded substrate-integrated waveguide (SIW) leaky-wave antenna operating in the 23–29.3 GHz frequency range. \
        By optimizing the geometric parameters of the radiating slots on the top and bottom layers, as well as the coupling slots in the middle layer, \
        the antenna’s impedance matching and radiation performance particularly near the broadside (normal) radiation condition at 28 GHz are improved,\
        enabling continuous main-beam scanning from the backward to the forward direction.\
        Specific objectives are as follows:\
        1. Achieve continuous beam scanning across the 23–29.3 GHz operating frequency range.\
        2. Attain a beam scanning range of approximately −27.5° to +14°.\
        3. Realize broadside radiation near 28 GHz, with the main-beam direction controlled within ±3°.\
        4. Achieve S11 < -10 dB across the 23–29.3 GHz range.\
        5. Achieve S11 < -12 dB within the 27.71–28.12 GHz range.\
        6. Attain a gain greater than 10 dBi near the broadside direction at 28 GHz."

        # Automated design process
        optimized_design = design_system.automate_design(user_demand)
        print("Optimized Metasurface Design:")
        print(optimized_design)


if __name__ == "__main__":
    main()
